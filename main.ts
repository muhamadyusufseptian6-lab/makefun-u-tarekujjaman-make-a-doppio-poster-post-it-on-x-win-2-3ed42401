// Doppio poster entry — main.ts (Node 22, stdlib only, deterministic).
//
// Copies POST.json from this repository into the output directory.
// That is all it does: the house reads the X post itself.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Resolve the repository from this script's location, never from the
// working directory.
const repoDir = dirname(fileURLToPath(import.meta.url));

const inputDir = process.env.MAKEFUN_INPUT_DIR ?? "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
void inputDir; // the entry needs no input files; the env is read for parity

// The output directory is provided by the harness; only ensure it exists.
mkdirSync(outputDir, { recursive: true });

// Copy POST.json (and nothing else, no dotfiles) to the output.
// The poster PNG is deliberately not copied: it only exists to be
// attached to the X post, and the house scores the post, not the file.
copyFileSync(join(repoDir, "POST.json"), join(outputDir, "POST.json"));
