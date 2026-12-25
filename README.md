# NEXT! for OpenXP

**WoW Forever · Test build for NEXT! 2.0.0-alpha.2**

Follow the current OpenXP guide with the NEXT! master button, keybind or macro. Pausing the guide removes its targets. You can target both quest enemies and friendly NPCs you need to speak to.

## Try the pilot

1. Back up your addon folders and SavedVariables. Use a separate test profile on WoW Forever (interface 16001).
2. Install matching builds of [NEXT! Connect](https://github.com/simonjacknine/next-connect) and [NEXT!](https://github.com/simonjacknine/next), plus [OpenXP 2.1.3 or later](https://github.com/mjared123/OpenXP).
3. Extract the plugin ZIP so that `Interface/AddOns/NextOpenXP/NextOpenXP.toc` exists. Enable all four addons and log in.
4. Type `/nextconnect` to enable or disable **OpenXP**. Use `/nextconnect status` to check host availability.

QuestieDB is optional for OpenXP guide targets. Its matching Forever database can help NEXT! resolve localized names.

The alpha uses your previous OpenXP choice, including character-specific choices. To roll back, exit WoW, remove the pilot folders and replace the entire `QuestTargets` folder with the standalone 1.9.x package. Keep your saved settings.

## Development

Run `python -m pytest -q tests` with pytest and Lupa installed. See the [host contract](docs/host.md) and [release checks](docs/release.md). Live-client checks remain required before release.
