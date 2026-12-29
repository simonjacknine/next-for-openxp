# OpenXP guide contract

`NextOpenXP` 1.0.0 registers `jacknine.next.openxp` with NextConnectAPI 1.0 as the `targetSource` for `guide:openxp`. The 2.0 Core alpha hands off that slot through Connect. The standalone 1.9.x package keeps its bundled adapter.

**Client preview** · WoW Forever, Classic Era. The [manifest](../tools/product.json) pins the tested interface numbers. Verify the host in game before release.

[OpenXP.toc](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/OpenXP.toc) lists 11509 and 16001. Exercise API 2 and a step change on both.

## Verified upstream

Reviewed [mjared123/OpenXP v2.1.3](https://github.com/mjared123/OpenXP/tree/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c) at `819e10fadba5e9e2dbd12f0609cc7c10d36cab1c` ([GPL-3.0](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/LICENSE)). The [TOC](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/OpenXP.toc#L1-L9) also lists Classic Era. This pilot supports Forever only.

Connect checks the installed version (minimum `2.1.3`), login, enablement and interface. The adapter checks for a numeric integer API version of at least 2 and both [public functions](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/Core/API.lua#L87-L115). Newer versions still need the same contract. The plugin uses dot calls and reads no host frames, private namespace or saved variables.

## Targets and updates

- `OpenXP.API.GetTargets()` returns a nearest-first list. The [2.1.3 implementation](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/UI/ActionButtons.lua#L519-L577) selects up to six names. The adapter preserves order and spelling, strips colour codes and outer whitespace, and keeps the first occurrence of each cleaned name. `enemy=true` becomes `mob` / `kill`. `enemy=false` becomes `npc` / `interact`. The public list has no NPC IDs. Core handles any name resolution and ranking.
- A paused guide, unloaded guide or step without targets returns `{}`. Only this empty list yields `ready` with zero candidates. A failed call, malformed or sparse list, more than 64 rows, or a nonempty list without usable targets yields `error` without candidates. Mixed lists retain safe rows. Names must pass the Core safety rules and fit 180 bytes after cleanup. Raw input is bounded at 1,024 bytes.
- `OpenXP.API.RegisterCallback(fn)` delivers `GUIDE_LOADED`, `STEP_CHANGED` and `STEPS_UPDATED` synchronously. The listener only invalidates the current Connect context. Core coalesces updates and defers reads during combat. There is no public unsubscribe function. Each API table gets one successful listener across retries and toggles. A failed registration can leave a retained callback, so it stays inert and requires a replacement registration function, a new API instance or a UI reload to retry.
- **Pause can be silent.** [Pause and resume](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/UI/MinimapButton.lua#L50-L62) send an internal settings message. The [runner](https://github.com/mjared123/OpenXP/blob/819e10fadba5e9e2dbd12f0609cc7c10d36cab1c/OpenXP/Engine/Runner.lua#L383-L410) can skip public notifications when the step and goals stay the same. Movement can also change the order. The paired Core samples the guide on its regular refresh and before preparing a master action. Each snapshot reads the current list, with no plugin ticker. Identical ordered names and roles retain their revision unless Core requests a newer one. A failed read or changed list advances it.

## Verification

Run `python -m pytest -q tests` with Lua 5.1 support from Lupa. The corresponding Core checkout provides `python tests/pilot_pair.py <connect> <openxp-plugin> <questie-plugin>` for the packaged alpha.

In the Forever client, test a kill step and a friendly step, pause and resume without moving, then unload the guide. Check the master button, keybinding and action-bar macro after each change. Repeat with combat ending, a disabled plugin and a reload. Confirm the native quest fallback and check for blocked actions. These client checks remain separate from the Lua tests.
