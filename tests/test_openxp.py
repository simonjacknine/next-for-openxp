"""Exercise the plugin's public Connect and OpenXP boundaries in Lua 5.1."""
from pathlib import Path

import pytest
from lupa.lua51 import LuaRuntime


PLUGIN = Path(__file__).resolve().parents[1] / "Plugin.lua"


def load(connect):
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        -- Even probing the host during registration would break late loading.
        setmetatable(_G, {__index=function(_, key)
            if key == "OpenXP" then error("premature host lookup") end
        end})
    """)
    lua.execute(connect)
    lua.execute('assert(loadstring(...))("NextOpenXP", {})', PLUGIN.read_text(encoding="utf-8"))
    lua.execute("setmetatable(_G, nil)")
    return lua


@pytest.fixture
def lua():
    runtime = load("""
        NextConnectAPI = {apiMajor=1, apiMinor=0, RegisterPlugin=function(meta, adapter)
            assert(not plugin)
            spec, plugin = meta, adapter
            return {}
        end}
    """)
    runtime.execute("""
        secret = {}
        function issecretvalue(value) return rawequal(value, secret) end
        wanted = {{name="Hogger", enemy=true}}
        reads, callbacks = 0, {}
        function newAPI()
            return {version=2,
                GetTargets=function(...)
                    assert(select("#", ...) == 0)
                    reads = reads + 1
                    return wanted
                end,
                RegisterCallback=function(fn)
                    assert(type(fn) == "function")
                    callbacks[#callbacks + 1] = fn
                    return true
                end}
        end
        OpenXP = {API=newAPI()}
        changes = {}
        function context(generation)
            return {id=spec.id, host="OpenXP", version="2.1.3", generation=generation,
                Invalidate=function(reason, revision)
                    changes[#changes+1] = {generation=generation, reason=reason, revision=revision}
                    return true
                end}
        end
    """)
    return runtime


@pytest.mark.parametrize("peer", ["nil", "false", "{}", "{apiMajor=1}", "{apiMajor=2, RegisterPlugin=error}"])
def test_missing_or_incompatible_connect_is_inert(peer):
    load(f"NextConnectAPI = {peer}")


def test_registers_only_forever_guide_and_probes_without_reading_targets(lua):
    lua.execute("""
        assert(spec.id == "jacknine.next.openxp" and spec.logicalSourceId == "guide:openxp")
        assert(spec.title == "OpenXP" and spec.version == "1.0.0")
        assert(spec.apiMajor == 1 and spec.minApiMinor == 0)
        assert(#spec.capabilities == 1 and spec.capabilities[1] == "targetSource")
        assert(#spec.interfaces == 1 and spec.interfaces[1] == 16001)
        assert(#spec.upstream == 1 and spec.upstream[1] == "OpenXP")
        assert(spec.minHostVersion == "2.1.3")
        assert(plugin.IsAvailable() == true)
        assert(reads == 0 and #callbacks == 0)
    """)


@pytest.mark.parametrize("broken", [
    "OpenXP=nil", "OpenXP=secret", "OpenXP.API=secret", "OpenXP.API={}",
    "OpenXP.API.version=1", "OpenXP.API.version='2'", "OpenXP.API.version=secret",
    "OpenXP.API.GetTargets=false", "OpenXP.API.RegisterCallback=nil",
    "OpenXP.API=setmetatable({}, {__index=function() error('private') end})",
])
def test_unavailable_or_incomplete_public_api_stays_inactive(lua, broken):
    lua.execute(broken)
    lua.execute("assert(plugin.IsAvailable() == false and reads == 0 and #callbacks == 0)")


def test_public_events_only_invalidate_the_current_activation(lua):
    lua.execute("""
        for generation=1, 25 do
            assert(plugin.OnEnable(context(generation)))
            assert(#callbacks == 1)
            callbacks[1]("SETTINGS_CHANGED")
            callbacks[1](secret)
            for _, event in ipairs({"GUIDE_LOADED", "STEP_CHANGED", "STEPS_UPDATED"}) do
                callbacks[1](event)
                local change = changes[#changes]
                assert(change.generation == generation)
                assert(change.reason:match("^[a-z][a-z0-9._%-]*$"))
            end
            plugin.OnDisable()
            callbacks[1]("STEP_CHANGED")
            assert(#changes == generation * 3 and reads == 0)
        end
    """)


def test_replaced_host_cannot_invalidate_even_while_plugin_is_enabled(lua):
    lua.execute("""
        local original = OpenXP.API
        assert(plugin.OnEnable(context(1)))
        OpenXP.API = newAPI()
        callbacks[1]("STEP_CHANGED")
        plugin.OnDisable()
        assert(plugin.OnEnable(context(2)))
        callbacks[1]("STEP_CHANGED")
        callbacks[2]("GUIDE_LOADED")
        assert(#changes == 1 and changes[1].generation == 2)
        OpenXP.API = original
        callbacks[1]("STEPS_UPDATED")
        assert(#changes == 1)
        plugin.OnDisable()
        assert(plugin.OnEnable(context(3)))
        callbacks[1]("STEP_CHANGED")
        assert(#callbacks == 2 and #changes == 2 and changes[2].generation == 3)
    """)


@pytest.mark.parametrize("failure", ["return false", "error('not ready')", "return secret", "return 1"])
def test_failed_registration_cannot_leave_live_or_accumulating_callbacks(lua, failure):
    lua.execute("""
        local register = OpenXP.API.RegisterCallback
        OpenXP.API.RegisterCallback = function(fn)
            register(fn)
            %s
        end
        for generation=1, 10 do
            assert(plugin.OnEnable(context(generation)) == false)
            plugin.OnDisable()
        end
        assert(#callbacks == 1)
        OpenXP.API.RegisterCallback = register
        assert(plugin.OnEnable(context(11)))
        callbacks[1]("STEP_CHANGED")
        callbacks[2]("STEP_CHANGED")
        assert(#changes == 1 and changes[1].generation == 11)
    """ % failure)


@pytest.fixture
def enabled(lua):
    lua.execute("""
        ctx = context(1)
        assert(plugin.OnEnable(ctx))
        function snapshot(request) return plugin.GetSnapshot(ctx, request or {}) end
    """)
    return lua


def test_nearest_first_safe_names_first_role_wins_and_no_host_tables_escape(enabled):
    enabled.execute(r"""
        wanted = {
            {name="  |cff00ff00Behüterin Ladimore|r  ", enemy=false, npcID=576},
            {name="Hogger", enemy=true, command="bad"},
            {name="Behüterin Ladimore", enemy=true},
            {name="Hogger", enemy=false},
            {name="金牙", enemy=true},
        }
        local result = snapshot()
        wanted[1].name = "reused"
        local c = result.candidates
        assert(result.status == "ready" and #c == 3)
        assert(c[1].targetName == "Behüterin Ladimore" and c[1].scope == "guide")
        assert(c[1].entityKind == "npc" and c[1].intent == "interact" and not c[1].npcID)
        assert(c[2].targetName == "Hogger" and c[2].scope == "guide")
        assert(c[2].entityKind == "mob" and c[2].intent == "kill" and not c[2].command)
        assert(c[3].targetName == "金牙")
    """)


def test_bad_rows_do_not_hide_safe_neighbours_or_inject_commands(enabled):
    enabled.execute(r"""
        wanted = {
            {name="A\n/run bad", enemy=true}, {name="A;B", enemy=true},
            {name="[harm] A", enemy=false}, {name="/target", enemy=true},
            {name="A|B", enemy=true}, {name="A\nB", enemy=true}, {name="  ", enemy=false},
            {name=string.rep("ä", 91), enemy=true}, {name=secret, enemy=true},
            {name="A", enemy=secret}, {name=42, enemy=false}, {name="A", enemy=1},
            {name="A"}, false, secret, setmetatable({}, {__index=function() error() end}),
            {name=string.rep("ä", 90), enemy=false},
        }
        local result = snapshot()
        assert(result.status == "ready" and #result.candidates == 1)
        assert(result.candidates[1].targetName == string.rep("ä", 90))
    """)


@pytest.mark.parametrize("bad_read", [
    "error('provider failed')", "return nil", "return 'bad'", "return secret",
    "return {junk=true}", "return {[2]=wanted[1]}", "return {{name='missing role'}}",
    "return setmetatable({}, {__index=wanted})",
    "local rows={}; for i=1,65 do rows[i]=wanted[1] end; return rows",
])
def test_failed_read_is_distinct_from_empty_then_recovers(enabled, bad_read):
    enabled.execute("""
        local before, get = snapshot(), OpenXP.API.GetTargets
        OpenXP.API.GetTargets = function() %s end
        local failure = snapshot()
        assert(failure.status == "error" and failure.candidates == nil)
        assert(failure.revision > before.revision)
        OpenXP.API.GetTargets = get
        local after = snapshot()
        assert(after.status == "ready" and after.candidates[1].targetName == "Hogger")
        assert(after.revision > failure.revision)
    """ % bad_read)


def test_silent_pause_resume_and_callback_updates_follow_current_request(enabled):
    enabled.execute("""
        local first = snapshot()
        assert(first.revision == snapshot().revision)
        wanted = {}
        local paused = snapshot()
        assert(paused.status == "ready" and #paused.candidates == 0)
        assert(paused.revision > first.revision and #changes == 0)
        wanted = {{name="Dughan", enemy=false}}
        local resumed = snapshot()
        assert(resumed.candidates[1].intent == "interact" and resumed.revision > paused.revision)
        wanted[1].enemy = true
        callbacks[1]("STEPS_UPDATED")
        local nextStep = snapshot({revision=resumed.revision, reason=changes[1].reason})
        assert(nextStep.revision > resumed.revision and nextStep.candidates[1].intent == "kill")
        assert(snapshot({requestedRevision=42}).revision >= 42)
    """)


def test_revision_exhaustion_cannot_publish_new_data_with_an_invalid_revision(enabled):
    enabled.execute("""
        assert(snapshot({requestedRevision=2147483647}).revision == 2147483647)
        wanted = {}
        local exhausted = snapshot()
        assert(exhausted.status == "error" and exhausted.candidates == nil)
        assert(exhausted.revision == 2147483647)
        plugin.OnDisable()
        ctx = context(2)
        assert(plugin.OnEnable(ctx))
        local fresh = snapshot()
        assert(fresh.status == "ready" and #fresh.candidates == 0)
    """)


def test_stale_context_cannot_read_or_publish_after_disable(enabled):
    enabled.execute("""
        plugin.OnDisable()
        assert(snapshot().status == "unavailable")
        local newer = context(2)
        assert(plugin.OnEnable(newer))
        assert(snapshot().status == "unavailable" and reads == 0)
        OpenXP.API.GetTargets = function()
            plugin.OnDisable()
            return wanted
        end
        local retired = plugin.GetSnapshot(newer, {})
        assert(retired.status == "unavailable" and retired.candidates == nil)
    """)


def test_missing_or_changed_host_cannot_publish_old_data(enabled):
    enabled.execute("""
        local api = OpenXP.API
        OpenXP = nil
        assert(snapshot().status == "unavailable" and reads == 0)
        OpenXP = {API=api}
        api.GetTargets = function()
            OpenXP.API = newAPI()
            return wanted
        end
        local interrupted = snapshot()
        assert(interrupted.status == "unavailable" and interrupted.candidates == nil)
        wanted = {{name="Goldtooth", enemy=true}}
        local current = snapshot()
        assert(current.candidates[1].targetName == "Goldtooth")
        assert(current.revision > interrupted.revision)
        callbacks[1]("GUIDE_LOADED")
        callbacks[2]("GUIDE_LOADED")
        assert(#changes == 1 and #callbacks == 2)
    """)
