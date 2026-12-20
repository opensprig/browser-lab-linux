// Boots the built image once in v86 (Node), waits for the shell prompt and saves the machine's state, so the
// learning portal can start labs from it in seconds instead of booting Linux each time.
// Usage: node make-state.mjs <dist folder> <memory MB> <output file>
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { V86 } from "v86";

const require = createRequire(import.meta.url);

const dist = path.resolve(process.argv[2] || "dist");
const memoryMb = Number(process.argv[3] || 128);
const out = process.argv[4] || "state.bin";
const CMDLINE = "rw root=host9p rootfstype=9p rootflags=trans=virtio,cache=loose modules=virtio_pci tsc=reliable console=ttyS0";
const TIMEOUT_MS = 15 * 60 * 1000;

const emulator = new V86({
  wasm_path: require.resolve("v86/build/v86.wasm"),
  memory_size: memoryMb * 1024 * 1024,
  vga_memory_size: 2 * 1024 * 1024,
  bios: { url: path.join(dist, "seabios.bin") },
  vga_bios: { url: path.join(dist, "vgabios.bin") },
  filesystem: { baseurl: path.join(dist, "rootfs-flat") + "/", basefs: path.join(dist, "rootfs.json") },
  bzimage_initrd_from_filesystem: true,
  // Second serial port for the lab helper (checks and setup scripts). The portal enables it too: the saved state
  // only restores into a machine that has it.
  uart1: true,
  // Third serial port: the learner's second terminal (Terminal 2), a second login as student.
  uart2: true,
  cmdline: CMDLINE,
  autostart: true,
  disable_keyboard: true,
  disable_mouse: true,
  disable_speaker: true,
});

const started = Date.now();
let text = "";
let saving = false;
const timer = setTimeout(() => {
  console.error("Timed out waiting for the shell prompt. Last output:\n" + text.slice(-2000));
  process.exit(1);
}, TIMEOUT_MS);
const progress = setInterval(() => console.log(`… ${Math.round((Date.now() - started) / 1000)} s, ${text.length} bytes of console output`), 30000);

emulator.add_listener("serial0-output-byte", (byte) => {
  const ch = String.fromCharCode(byte);
  process.stdout.write(ch);
  text += ch;
  if (!saving && text.includes("automatic login") && /\$ $/.test(text)) {
    saving = true;
    // Give the shell a moment to settle, make sure the lab helper answers, then save.
    setTimeout(async () => {
      try {
        await helperCheck();
        const state = await emulator.save_state();
        fs.writeFileSync(out, Buffer.from(state));
        console.log(`\nSaved ${out}: ${(state.byteLength / 1048576).toFixed(1)} MB after ${Math.round((Date.now() - started) / 1000)} s`);
        clearTimeout(timer); clearInterval(progress);
        await emulator.destroy();
        process.exit(0);
      } catch (err) {
        console.error("Saving the state failed:", err);
        process.exit(1);
      }
    }, 3000);
  }
});

// The lab helper must answer on ttyS1 before the machine is saved: send a small script and wait for its reply.
function helperCheck() {
  return new Promise((resolve, reject) => {
    let got = "";
    const t = setTimeout(() => reject(new Error("The lab helper did not answer on ttyS1. Got: " + JSON.stringify(got.slice(-300)))), 30000);
    emulator.add_listener("serial1-output-byte", (b) => {
      got += String.fromCharCode(b);
      const m = /DONE ping (\d+) (\S*)\r?\n/.exec(got);
      if (m) {
        clearTimeout(t);
        const out = Buffer.from(m[2], "base64").toString();
        console.log(`\nLab helper answered: exit ${m[1]}, output ${JSON.stringify(out)}`);
        if (m[1] !== "0" || !out.includes("uid=0")) reject(new Error("The lab helper did not run the script as root."));
        else resolve();
      }
    });
    const script = Buffer.from("id; echo ok").toString("base64");
    emulator.serial_send_bytes(1, new TextEncoder().encode(`RUN ping 10 ${script}\n`));
  });
}
