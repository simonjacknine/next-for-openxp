local connect = _G.NextConnectAPI
if type(connect) ~= "table" or connect.apiMajor ~= 1 or type(connect.RegisterPlugin) ~= "function" then return end

local adapter = {}
local MAX_REVISION = 2147483647

local function readable(value)
    return not (issecretvalue and issecretvalue(value))
end

local function plain(value)
    return readable(value) and type(value) == "table" and getmetatable(value) == nil
end

local function host()
    local addon = _G.OpenXP
    local api = plain(addon) and addon.API
    if plain(api) and readable(api.version) and type(api.version) == "number"
        and api.version >= 2 and api.version % 1 == 0
        and readable(api.GetTargets) and type(api.GetTargets) == "function"
        and readable(api.RegisterCallback) and type(api.RegisterCallback) == "function" then
        return api
    end
end

function adapter.IsAvailable()
    return host() ~= nil
end

local active
local events = {GUIDE_LOADED=true, STEP_CHANGED=true, STEPS_UPDATED=true}
local subscriptions = setmetatable({}, {__mode="kv"})

-- v2 notifies synchronously and cannot unregister. The permanent listener
-- belongs to the API instance. Only a live activation can issue a request.
local function subscribe(api)
    if subscriptions[api] == true then return true end
    local register = api.RegisterCallback
    -- A failed host might have kept the listener before raising an error.
    -- Try it again only when the host supplies a new registration function.
    if subscriptions[api] == register then return false end
    subscriptions[api] = register
    local accepted = false
    local ok, result = pcall(register, function(event)
        local session = active
        if accepted and session and session.api == api and readable(event)
            and events[event] and host() == api then
            session.context.Invalidate("guide_step")
        end
    end)
    if not ok or not readable(result) or result ~= true then return false end
    accepted = true
    subscriptions[api] = true
    return true
end

function adapter.OnEnable(context)
    local api = host()
    if not api or not subscribe(api) or host() ~= api then return false end
    active = {api=api, context=context, revision=0}
    return true
end

function adapter.OnDisable()
    active = nil
end

-- Match the legacy guide's spelling and colour cleanup. Bound the raw
-- string before pattern matching, then enforce the v1 byte limit.
local function safeName(name)
    if not readable(name) or type(name) ~= "string" or #name > 1024 then return end
    name = name:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):match("^%s*(.-)%s*$")
    if name ~= "" and #name <= 180 and not name:find("[%c%[%];/|]") then return name end
end

local function listSize(targets)
    if not plain(targets) then return end
    local count, last = 0, 0
    for index in next, targets do
        if not readable(index) or type(index) ~= "number" or index < 1
            or index > 64 or index % 1 ~= 0 then return end
        count = count + 1
        if index > last then last = index end
    end
    if count == last then return count end
end

local function normalize(targets)
    local count = listSize(targets)
    if not count then return end
    local candidates, seen, keys = {}, {}, {}
    for i = 1, count do
        local row = targets[i]
        if plain(row) and readable(row.enemy) and type(row.enemy) == "boolean" then
            local name = safeName(row.name)
            if name and not seen[name] then
                seen[name] = true
                candidates[#candidates+1] = {targetName=name, scope="guide",
                    entityKind=row.enemy and "mob" or "npc", intent=row.enemy and "kill" or "interact"}
                keys[#keys+1] = (row.enemy and "+" or "-") .. name
            end
        end
    end
    if count > 0 and #candidates == 0 then return end
    return candidates, table.concat(keys, "\n")
end

local function read(session)
    local api = host()
    if not api then return "unavailable" end
    if api ~= session.api then
        if not subscribe(api) then return "error" end
        if active ~= session or host() ~= api then return "unavailable" end
        session.api = api
    end
    local ok, targets = pcall(api.GetTargets)
    if active ~= session or host() ~= api then return "unavailable" end
    if not ok then return "error" end
    local candidates, key = normalize(targets)
    if not candidates then return "error" end
    return "ready", candidates, key
end

function adapter.GetSnapshot(context, request)
    local session = active
    if not session or session.context ~= context then return {status="unavailable", revision=0} end
    -- Pause and movement can change the list without a public step event.
    -- Always ask the host, retaining only an ordered key for equal revisions.
    local status, candidates, key = read(session)
    if not key or key ~= session.key then session.revision = session.revision + 1 end
    session.key = key
    if request and request.requestedRevision then
        session.revision = math.max(session.revision, request.requestedRevision)
    end
    -- Only a new activation can reset a v1 source's revision.
    if session.revision > MAX_REVISION then return {status="error", revision=MAX_REVISION} end
    return {status=status, revision=session.revision, candidates=candidates}
end

connect.RegisterPlugin({
    id="jacknine.next.openxp", logicalSourceId="guide:openxp",
    title="OpenXP", version="1.0.0", apiMajor=1, minApiMinor=0,
    upstream={"OpenXP"}, minHostVersion="2.1.3", interfaces={16001, 11509},
    capabilities={"targetSource"},
}, adapter)
