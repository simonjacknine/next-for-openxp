<h1 align="center">
  <img src="https://raw.githubusercontent.com/simonjacknine/next/f8ca33fbacf14aca8d17c324d366c4e4a03fdace/docs/images/next.png" width="88" height="88" alt=""><br>
  Next! for OpenXP
</h1>

<p align="center">
  <strong>Follow your current guide step.</strong><br>
  Use your Next! button, keybind or macro to select the enemies and friendly NPCs in OpenXP.
</p>

<p align="center">
  <a href="https://github.com/simonjacknine/next/issues/156"><img src="https://img.shields.io/badge/Next%21_2.0-alpha-2563eb?logo=github" height="20" alt="Next! 2.0 alpha"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/WoW-2%20clients-965b13" height="20" alt="WoW Forever, Classic Era"></a>
  <a href="https://github.com/simonjacknine/next-connect"><img src="https://img.shields.io/badge/Connect_API-v1-17756a" height="20" alt="Connect API version 1"></a>
  <a href="https://github.com/simonjacknine/addongazette"><img src="https://simonjacknine.github.io/addongazette/addons/badge.svg" height="20" alt="Addon Gazette supported"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/simonjacknine/next-for-openxp?color=64748b" height="20" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#installation"><strong>Installation</strong></a> ·
  <a href="https://github.com/simonjacknine/next">Next!</a> ·
  <a href="https://github.com/simonjacknine/next/issues/156">2.0 roadmap</a> ·
  <a href="https://github.com/simonjacknine/next-for-openxp/tree/codex/issue-156-e04-openxp">Source code</a> ·
  <a href="https://github.com/simonjacknine/next-for-openxp/issues">Report a problem</a>
</p>

> [!IMPORTANT]
> **Development alpha.** Use a separate WoW profile and matching test packages. If you play with [Next! 1.9.x](https://github.com/simonjacknine/next/releases/latest), keep your existing setup.

## Installation

**Preview clients** · WoW Forever, Classic Era. Install the matching host version for your client.

Use the **Next! 2.0.0-alpha.13** test set. Close WoW and back up your addon folders and SavedVariables first.

| Install | Purpose |
| --- | --- |
| [Next! Connect](https://github.com/simonjacknine/next-connect) | Manages the plugin and its settings. |
| [Next!](https://github.com/simonjacknine/next) | Provides the targeting button, keybinds and macros. |
| [OpenXP 2.1.3 or later](https://github.com/mjared123/OpenXP) | Supplies the OpenXP guide. |
| **NextOpenXP** | Connects OpenXP to Next!. |

Extract the plugin under `Interface/AddOns` so that `NextOpenXP/NextOpenXP.toc` exists. Enable all four addons and type `/nextconnect` in game.

## Playing with OpenXP

1. Start a guide and select a step with an enemy or an NPC to talk to.
2. Press your Next! key. The guide contributes the targets for that step alongside your quest targets.
3. Pause the guide to remove its targets. Resume to continue where you left off.

You can turn the plugin off in **Next! Connect**. Your previous OpenXP preference carries over. QuestieDB is optional for OpenXP targets and can help match localized NPC names.

[Try the pilot checklist](https://github.com/simonjacknine/next/blob/f8ca33fbacf14aca8d17c324d366c4e4a03fdace/docs/architecture/e04.md) · [Add Questie tracker buttons](https://github.com/simonjacknine/next-for-questie)

## Support

Run `/nextconnect status OpenXP` in the current Connect build.
In your public [issue](https://github.com/simonjacknine/next-for-openxp/issues/new), share **only the affected status line**, the client build, relevant versions and steps to reproduce the problem.
On older versions, copy just that line from `/nextconnect status`. Hide chat, names and paths in screenshots. Keep full status lists, debug output, deletion codes and SavedVariables private.

[Feedback privacy and deletion](https://feedback.jacknine.org/privacy)

<details>
<summary><strong>Rollback and development</strong></summary>

Close WoW before switching versions. Remove the alpha folders and restore your original addon folders. Keep your SavedVariables backup until you have checked your settings in game.

- [Source and tests](https://github.com/simonjacknine/next-for-openxp/tree/codex/issue-156-e04-openxp) · [Changes](https://github.com/simonjacknine/next-for-openxp/blob/codex/issue-156-e04-openxp/docs/release-enUS.md)
- [Technical reference](https://github.com/simonjacknine/next-for-openxp/blob/codex/issue-156-e04-openxp/docs/host.md) · [Release checks](https://github.com/simonjacknine/next-for-openxp/blob/codex/issue-156-e04-openxp/docs/release.md)
- [License](LICENSE) · [Report a problem with the base addon](https://github.com/simonjacknine/next/issues)

Run `python -m pytest -q tests` from the development checkout with pytest and Lupa installed.

</details>
