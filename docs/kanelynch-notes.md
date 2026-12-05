
**The resampler made per channel count (console_opcm2, 2026-12-05 20:00-20:07).** ResampleFrames<CH> (1, 2, 4, 6, 8): the channel count known to the compiler (the 4-channel music had the generic loop) and two output frames side by side; the same products added in the same order, so the samples are the same: a PC test of the old loop against the new (5 ratios incl. 147/320, 1-8 channels, the edges; -O0, -O2, -O3 -ffp-contract=fast) gave 2,197,516 samples, none different. The same route on the console (menu, Chapter 1, its cutscene, gameplay), the same toml; from the cutscene on:

| | console_opcm1 (before) | console_opcm2 (after) |
|---|---|---|
| PCM made | 418 KB/s | 411 KB/s |
| in the reads, a second | 76.9 ms (7.7 % of a core) | 56.1 ms (5.6 %) |
| decode | 28.7 ms | 29.4 ms |
| resample | 40.7 ms (99.8 ms a MB) | 19.8 ms (49.2 ms a MB) |
| longest read in play | 115.6 ms | 81.8 ms |
| the level load (9.98 MB) | 3,381 ms, longest read 1,040 ms | 2,536 ms, longest read 779 ms |

Two runs of two builds (the change is in the code timed, and ms a MB of PCM is the figure compared); 30 fps held in both. Left: Opus decode itself (libopus 1.3, 29 ms a second).
