// A make.fun entry for a sponsored post-on-X bounty (Node 22, standard
// library only). The entry itself is the post on X: this program only
// carries POST.json from the repository into the output directory, where
// the house reads the post's address and fetches its public counts. It
// writes nothing about the post, because the house reads the post itself.
//
// Outside the grader, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR stand in
// for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

// Why this file stays this small: the entry is the post on X, not a
// program. The grader runs this twice and both runs must write the same
// bytes, so there is deliberately no date, no random value and no network
// here — just the one copy, which either lands or exits non-zero.
const botDir = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outDir, { recursive: true });

try {
  copyFileSync(join(botDir, "POST.json"), join(outDir, "POST.json"));
} catch (error) {
  console.error(
    `Could not copy POST.json out of ${botDir}: ${(error as Error).message}`,
  );
  process.exit(1);
}
