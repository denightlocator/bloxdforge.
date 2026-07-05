import json, re, html
from pathlib import Path

api_methods_raw = '''
api.setVelocity(playerId, x, y, z)|Player Actions|Sets a player or entity velocity immediately. Useful for launch pads, knockback, elevators, and parkour mechanics.|void
api.applyImpulse(playerId, x, y, z)|Player Actions|Applies a one-shot impulse to a player or entity without permanently setting velocity.|void
api.setCameraDirection(playerId, [x, y, z])|Player Actions|Forces the player's camera to point in a direction vector.|void
api.forceRespawn(playerId)|Player Actions|Forces a player to respawn according to world respawn rules or callback logic.|void
api.setPlayerPose(playerId, pose)|Player Actions|Changes the visible pose/animation state of a player. Poses include normal, zombie, driving, sitting, and others.|void
api.setPlayerOpacity(playerId, opacity)|Player Actions|Changes player opacity. Use values between 0 and 1 for transparent effects.|void
api.kickPlayer(playerId, reason)|Player Actions|Kicks a player from the world with a reason string.|void
api.sendMessage(playerId, text, { color: "orange" })|Messaging|Sends a chat-style message to one player with optional text styling.|void
api.broadcastMessage(text, { color: "red" })|Messaging|Sends a chat-style message to every player currently in the world.|void
api.sendFlyingMiddleMessage(playerId, [textArray], speed)|Messaging|Shows animated text flying through the middle of one player's screen.|void
api.sendTopRightHelper(playerId, iconName, text, styleOptions)|Messaging|Displays a top-right helper prompt with an icon and styled text.|void
api.getPosition(entityId)|Entity & Block Control|Returns the current [x, y, z] position of a player, mob, or entity.|[number, number, number]
api.setPosition(entityId, x, y, z)|Entity & Block Control|Teleports a player, mob, or entity to exact coordinates.|void
api.getPlayerIds(maxResults?)|Entity & Block Control|Returns player ids currently in the world, optionally limited by maxResults.|PlayerId[]
api.playerIsInGame(playerId)|Entity & Block Control|Checks whether a player id still refers to an active player.|boolean
api.getNumPlayers()|Entity & Block Control|Returns the current player count.|number
api.getBlockCoordinatesPlayerStandingOn(playerId)|Entity & Block Control|Returns the block coordinates under the player's feet.|[number, number, number]
api.getBlockTypesPlayerStandingOn(playerId)|Entity & Block Control|Returns block names/types under the player's feet.|string[]
api.setBlock(x, y, z, blockName)|Entity & Block Control|Changes one block in the world to blockName.|void
api.getBlock(x, y, z)|Entity & Block Control|Reads the block name at coordinates.|string
api.setBlockRect(pos1, pos2, blockName)|Entity & Block Control|Fills a rectangular cuboid between two position arrays with a block.|void
api.fill(x1, y1, z1, x2, y2, z2, blockName)|Entity & Block Control|Fills a rectangular cuboid between coordinate corners with a block.|void
api.getHealth(entityId)|Health & Damage|Gets current health of a player, mob, or lifeform entity.|number
api.setHealth(entityId, health)|Health & Damage|Sets exact health for a player, mob, or lifeform.|void
api.applyHealthChange(entityId, delta)|Health & Damage|Adds or subtracts health. Negative delta damages; positive delta heals.|void
api.killLifeform(entityId)|Health & Damage|Immediately kills a lifeform if it can be killed.|void
api.getCurrentKillstreak(playerId)|Health & Damage|Returns a player's current killstreak count.|number
api.clearKillstreak(playerId)|Health & Damage|Resets a player's current killstreak.|void
api.isAlive(lifeformId)|Health & Damage|Checks if a player, mob, or lifeform is alive.|boolean
api.giveItem(playerId, itemName, amount, itemAttributes?)|Inventory & Items|Gives an item stack to a player, optionally with custom item attributes.|void
api.removeItemName(playerId, itemName, amount)|Inventory & Items|Removes a number of items matching itemName from a player's inventory.|void
api.getHeldItem(playerId)|Inventory & Items|Returns information about the item currently held by the player.|ItemStack | null
api.setItemSlot(playerId, slotIndex, itemName, amount?)|Inventory & Items|Sets a specific inventory slot to an item and amount.|void
api.clearInventory(playerId)|Inventory & Items|Removes all items from a player's inventory.|void
api.getStandardChestItems([x, y, z])|Chest & Crafting|Returns the contents of the standard chest at a position.|ItemStack[]
api.setStandardChestItemSlot([x, y, z], slotIndex, itemName, amount?)|Chest & Crafting|Sets a slot in a standard chest at a position.|void
api.editItemCraftingRecipes(playerId, itemName, recipesArray)|Chest & Crafting|Overrides crafting recipes for an item for one player.|void
api.resetItemCraftingRecipes(playerId, itemName)|Chest & Crafting|Restores default crafting recipes for an item for one player.|void
api.setClientOption(playerId, optionName, value)|Client Options|Sets one client option for a player such as speed, health, UI, or permissions.|void
api.getClientOption(playerId, optionName)|Client Options|Reads the current value of one client option for a player.|any
api.setClientOptions(playerId, optionsObject)|Client Options|Sets multiple client options in one call.|void
api.setClientOptionToDefault(playerId, optionName)|Client Options|Resets one client option for a player to its default value.|void
api.attemptSpawnMob(mobType, x, y, z, spawnOpts?)|Mob Control|Attempts to spawn a mob. Spawn callbacks can prevent it.|MobId | null
api.getDefaultMobSetting(mobType, setting)|Mob Control|Reads a default mob setting for a mob type.|any
api.setDefaultMobSetting(mobType, setting, value)|Mob Control|Overrides a default setting for future mobs of that type.|void
api.getMobSetting(mobId, setting, returnDefaultIfNotOverridden?)|Mob Control|Reads a setting from a spawned mob, optionally falling back to defaults.|any
api.setMobSetting(mobId, setting, value)|Mob Control|Overrides a setting on one spawned mob.|void
api.getMobAiState(mobId)|Mob Control|Returns current AI state and parameters for a mob.|{ state: string, params: object }
api.setMobAiState(mobId, state, params)|Mob Control|Sets a mob AI behavior state and state-specific parameters.|void
api.createBloxdMeshEntity(type, x, y, z, opts?)|Mesh Entities|Creates a visual/physical mesh entity such as Box, BloxdBlock, Person, or ParticleEmitter.|EntityId
api.updateEntityNodeMeshAttachment(entityId, nodeName, meshType, meshOpts, position, rotation)|Mesh Entities|Attaches or updates a mesh on a named node of an entity.|void
api.scalePlayerMeshNodes(entityId, scalingMap)|Mesh Entities|Scales selected player mesh nodes for custom avatars or effects.|void
api.changePlayerIntoSkin(entityId, part, skinName)|Mesh Entities|Changes a player/person mesh skin part to a named skin.|void
api.setWorldBlock(x, y, z, blockName)|World & Environment|Changes a block as a world-level modification.|void
api.setTimeOfDay(time)|World & Environment|Sets world time of day. Values depend on game API expectations.|void
api.setWeather(weatherType)|World & Environment|Changes the current weather.|void
api.createShopItem(categoryKey, itemKey, shopItemConfig)|Shops|Creates a shop item in a category.|void
api.updateShopItem(categoryKey, itemKey, shopItemConfig)|Shops|Updates an existing shop item configuration.|void
api.removeShopItem(categoryKey, itemKey)|Shops|Removes an item from the shop.|void
api.showShopMenu(playerId, categoryKey?)|Shops|Opens the shop menu for a player, optionally to a category.|void
api.hideShopMenu(playerId)|Shops|Closes the shop menu for a player.|void
api.getDbValue(key)|Database & Persistence|Reads a world database value by key.|any
api.setDbValue(key, value)|Database & Persistence|Writes a world database value by key.|void
api.getS3Object(key)|Database & Persistence|Reads a larger persisted S3 object by key.|any
api.setS3Object(key, value)|Database & Persistence|Writes a larger persisted S3 object by key.|void
api.applyEffect(playerId, effectName, durationMs?, { inbuiltLevel: number })|Effects & Particles|Applies an inbuilt effect to a player for a duration and level.|void
api.removeEffect(playerId, effectName)|Effects & Particles|Removes an active effect from a player.|void
api.playParticleEffect(particleOpts)|Effects & Particles|Plays a temporary particle system using TempParticleSystemOpts.|void
api.playSound(playerId, soundName, volume, rate, posSettings?)|Effects & Particles|Plays a sound for one player.|void
api.broadcastSound(soundName, volume, rate, posSettings?, exceptPlayerId?)|Effects & Particles|Plays a sound for everyone, optionally excluding one player.|void
api.log(...args)|Utility|Prints values to the debug console. console.log is identical in Bloxd.|void
api.now()|Utility|Returns current time in milliseconds. Date.now() also works.|number
api.checkValid(entityId)|Utility|Checks if an entity id still refers to a valid entity.|boolean
api.setCallbackValueFallback(callbackName, defaultValue)|Utility|Sets a fallback return value for a callback when code fails or returns undefined.|void
'''

callbacks_raw = '''
tick = () => {}|Runs repeatedly in World Code. Keep it tiny and throttle expensive logic.|void
onClose = (serverIsShuttingDown) => {}|Runs when the world/server closes.|void
onPlayerJoin = (playerId) => {}|Runs when a player joins the world.|void
onPlayerLeave = (playerId, serverIsShuttingDown) => {}|Runs when a player leaves.|void
onPlayerJump = (playerId) => {}|Runs when a player jumps.|void
onRespawnRequest = (playerId) => {}|Runs when a player requests respawn.|[x, y, z] or true
playerCommand = (playerId, command) => {}|Runs when a player enters a command.|void
onPlayerChat = (playerId, message) => {}|Runs when a player sends chat.|void
onPlayerChangeBlock = (playerId, x, y, z, fromBlock, toBlock, droppedItem, fromBlockInfo, toBlockInfo) => {}|Runs when a player tries to change/place/break a block.|"preventChange" | "preventDrop" | [x, y, z]
onPlayerDropItem = (playerId, itemName, itemAmount, x, y, z) => {}|Runs when a player drops an item.|void
onPlayerPickedUpItem = (playerId, itemName, itemAmount) => {}|Runs when a player picks up an item.|void
onPlayerSelectInventorySlot = (playerId, slotIndex) => {}|Runs when selected hotbar/inventory slot changes.|void
onBlockStand = (playerId, x, y, z, blockName) => {}|Runs when a player stands on a block.|void
onPlayerAttemptCraft = (playerId, itemName, craftingIdx, craftTimes) => {}|Runs before a player crafts.|"preventCraft"
onPlayerCraft = (playerId, itemName, craftingIdx, craftTimes) => {}|Runs after successful crafting.|void
onPlayerAttemptOpenChest = (playerId, x, y, z, isMoonstoneChest, isIronChest) => {}|Runs before chest open.|"preventOpen"
onPlayerOpenedChest = (playerId, x, y, z, isMoonstoneChest, isIronChest) => {}|Runs after chest open.|void
onPlayerMoveItemOutOfInventory = (playerId, itemName, itemAmount, fromIdx, movementType) => {}|Runs before item leaves inventory.|"preventChange"
onPlayerMoveInvenItem = (playerId, fromIdx, toStartIdx, toEndIdx, amt) => {}|Runs before inventory item move.|"preventChange"
onPlayerMoveItemIntoIdxs = (playerId, start, end, moveIdx, itemAmount) => {}|Runs before moving item into slot range.|"preventChange"
onPlayerSwapInvenSlots = (playerId, idx1, idx2) => {}|Runs before inventory slot swap.|"preventChange"
onPlayerMoveInvenItemWithAmt = (playerId, i, j, amt) => {}|Runs before moving specific amount between slots.|"preventChange"
onPlayerAttemptAltAction = (playerId, x, y, z, block, targetEId) => {}|Runs before alt action/right click behavior.|"preventAction"
onPlayerAltAction = (playerId, x, y, z, block, targetEId) => {}|Runs after alt action.|void
onPlayerClick = (playerId, x, y, z, block) => {}|Runs when player clicks.|void
onPlayerClickUp = (playerId, x, y, z, block) => {}|Runs when player releases click.|void
onClientOptionUpdated = (playerId, option, value) => {}|Runs after client option update.|void
onMobSettingUpdated = (mobId, setting, value) => {}|Runs after mob setting update.|void
onInventoryUpdated = (playerId) => {}|Runs after player inventory changes.|void
onChestUpdated = (initiatorEId, isMoonstoneChest, x, y, z) => {}|Runs after chest content changes.|void
onWorldChangeBlock = (x, y, z, fromBlock, toBlock, info) => {}|Runs when world-level block changes.|void
onCreateBloxdMeshEntity = (eId, type, initiatorId) => {}|Runs when mesh entity is created.|void
onEntityCollision = (eId, otherEId) => {}|Runs when two entities collide.|void
onPlayerAttemptSpawnMob = (playerId, mobType, x, y, z) => {}|Runs before player-spawned mob appears.|"preventSpawn"
onWorldAttemptSpawnMob = (mobType, x, y, z) => {}|Runs before world-spawned mob appears.|"preventSpawn"
onPlayerSpawnMob = (playerId, mobType, x, y, z, mobId) => {}|Runs after player-spawned mob appears.|void
onWorldSpawnMob = (mobType, x, y, z, mobId) => {}|Runs after world-spawned mob appears.|void
onWorldAttemptDespawnMob = (mobId) => {}|Runs before mob despawn.|"preventDespawn"
onMobDespawned = (mobId) => {}|Runs after mob despawn.|void
onPlayerAttack = (playerId) => {}|Runs when player attacks.|void
onPlayerDamagingOtherPlayer = (attackingPlayer, damagedPlayer, damageDealt, withItem, bodyPartHit, damagerDbId) => {}|Runs before player damages another player.|"preventDamage" | number
onPlayerDamagingMob = (playerId, mobId, damageDealt, withItem, damagerDbId) => {}|Runs before player damages mob.|"preventDamage" | number
onMobDamagingPlayer = (attackingMob, damagedPlayer, damageDealt, withItem) => {}|Runs before mob damages player.|"preventDamage" | number
onMobDamagingOtherMob = (attackingMob, damagedMob, damageDealt, withItem) => {}|Runs before mob damages another mob.|"preventDamage" | number
onAttemptKillPlayer = (killedPlayer, attackingLifeform) => {}|Runs before a player death is finalized.|"preventDeath"
onPlayerKilledOtherPlayer = (attackingPlayer, killedPlayer, damageDealt, withItem) => {}|Runs after player kills player.|"keepInventory"
onMobKilledPlayer = (attackingMob, killedPlayer, damageDealt, withItem) => {}|Runs after mob kills player.|"keepInventory"
onPlayerKilledMob = (playerId, mobId, damageDealt, withItem) => {}|Runs after player kills mob.|"preventDrop"
onMobKilledOtherMob = (attackingMob, killedMob, damageDealt, withItem) => {}|Runs after mob kills mob.|"preventDrop"
onPlayerPotionEffect = (initiatorId, targetId, effectName, duration, level) => {}|Runs before potion/effect is applied.|"preventEffect"
onPlayerDamagingMeshEntity = (playerId, entityId, damage) => {}|Runs when player damages mesh entity.|void
onPlayerBreakMeshEntity = (playerId, entityId) => {}|Runs when player breaks mesh entity.|void
onPlayerUsedThrowable = (playerId, throwableName, thrownEntityId) => {}|Runs when throwable is used.|void
onPlayerThrowableHitTerrain = (playerId, throwableName, thrownEntityId) => {}|Runs when throwable hits terrain.|void
onTouchscreenActionButton = (playerId, touchDown) => {}|Runs when mobile action button changes state.|void
onTaskClaimed = (playerId, taskId, isPromoTask, claimedRewards) => {}|Runs when task reward is claimed.|void
onChunkLoaded = (chunkId, chunk, wasPersistedChunk) => {}|Runs after a chunk loads.|void
onPlayerRequestChunk = (playerId, chunkX, chunkY, chunkZ, chunkId) => {}|Runs when player requests a chunk.|void
onItemDropCreated = (itemEId, itemName, itemAmount, x, y, z) => {}|Runs when item drop entity is created.|void
onPlayerStartChargingItem = (playerId, itemName) => {}|Runs when player starts charging a chargeable item.|void
onPlayerFinishChargingItem = (playerId, itemName) => {}|Runs when player finishes charging item.|void
onPlayerFinishQTE = (playerId, success) => {}|Runs after quick-time event finishes.|void
onPlayerToggledShopMenu = (playerId, isOpen) => {}|Runs when shop menu opens/closes.|void
onPlayerBoughtShopItem = (playerId, categoryKey, itemKey, item, userInput) => {}|Runs after shop purchase.|void
doPeriodicSave = () => {}|Optional save hook for periodic persistence.|void
'''

client_options = '''airAccScale, airFrictionScale, airJumpCount, airMomentumConservation, ambientLightColourOverride, arrowPotionEffectDuration, auraPerLevel, autoRespawn, bounciness, bunnyhopMaxMultiplier, cameraRoll, cameraRollTransitionMs, cameraTint, canAltAction, canChange, canClimbWalls, canCraft, canCrouch, compassTarget, creative, crosshairText, crouchingSpeed, crouchMobDetectionRadiusMultiplier, dealingDamageDefaultMultiplier, dealingDamageHeadMultiplier, dealingDamageLegMultiplier, dealingDamageMultiplier, defaultBlock, droppedItemScale, forcedCameraDirection, forcedCameraDirectionTransitionMs, groundArrowPath, groundFrictionScale, healthRegenAmount, healthRegenInterval, healthRegenStartAfter, heldLightColourOverride, hideCoordinates, horizontalKnockbackMultiplier, initialHealth, initialShield, inventoryItemsMoveable, invincible, jumpAmount, killstreakDuration, lightingOverride, lobbyLeaderboardInfo, maxAuraLevel, maxHealth, maxPlayerZoom, maxShield, middleTextLower, middleTextUpper, minChunkAddDist, movementBasedFovScale, music, musicVolumeLevel, numClosestPlayersVisible, respawnButtonText, RightInfoText, runningSpeed, secsToRespawn, showBasicMovementControls, showKillfeed, showPlayersInUnloadedChunks, showProgressBar, skyBox, skyLightColourOverride, speedMultiplier, splashPotionEffectDuration, stompDamageMultiplier, stompDamageRadius, strictFluidBuckets, touchscreenActionButton, ttbMultiplier, useFullInventory, useInventory, usePlayAgainButton, verticalKnockbackMultiplier, walkingSpeed, zoomOutDistance'''
mob_settings = '''attackDamage, attackEffectDuration, attackEffectName, attackImpulse, attackInterval, attackItemName, attackRadius, attackSound, attackSoundRate, attackSoundVolume, canBeTamed, canDespawn, chaseRange, damageReduction, despawnDistance, displayName, dropItems, followRange, health, height, hideNameTag, hitboxHeight, hitboxWidth, idleSound, idleSoundInterval, idleSoundRate, idleSoundVolume, isInvincible, isPassive, jumpPower, knockbackResistance, maxHealth, movementSpeed, nameTagAlwaysVisible, nameTagBackgroundColor, nameTagInfo, nameTagTextColor, nameTagYOffset, onAttackCallback, onDeathCallback, onDespawnCallback, onHitCallback, onSpawnCallback, onTamedCallback, physicsEnabled, renderDistance, scale, showHealthBar, sound, soundRate, soundVolume, stepHeight, stepSound, stepSoundRate, stepSoundVolume, tamedFollowRange, tamedMovementSpeed, targetLifeforms, texture, textureVariation, walkAnimationSpeed, width'''
ai_states = ['idle','wander','chase','flee','attack','follow','patrol','look_at','dance','sleep','eat_grass']
types = '''CustomTextStyling, EntityMeshScalingMap, EntityName, IngameIconName, ParticleSystemBlendMode, RecipesForItem, StyledIcon, StyledText, TempParticleSystemOpts, TranslatedText, ItemAttributes, WalkThroughType, WorldBlockChangedInfo, EarthSkyBox, ShopItem, ShopItemUserInput, ShopCategoryConfig, MobSpawnOpts, MeshEntityOpts (Box | BloxdBlock | Person | ParticleEmitter), CommonMeshEntityOpts, MeshEntityPhysicsOpts, AnimationSchema, BlockbenchAnimationSchema'''

def params_from_sig(sig):
    m=re.search(r'\((.*)\)', sig)
    if not m: return []
    s=m.group(1)
    # protect object literal comma? simple split respecting brackets/braces
    parts=[]; cur=''; depth=0
    for ch in s:
        if ch in '[{(': depth+=1
        elif ch in ']})': depth-=1
        if ch==',' and depth==0:
            parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    out=[]
    for p in parts:
        name=p.strip()
        typ='any'
        desc='Value passed to '+sig.split('(')[0]+'.'
        req=not name.endswith('?')
        lname=name.replace('?','')
        if lname in ('playerId','myId','attackingPlayer','damagedPlayer','killedPlayer','initiatorId'): typ='PlayerId'; desc='Player id supplied by Bloxd or returned by api.getPlayerIds().'
        elif lname in ('entityId','eId','otherEId','targetEId','lifeformId','mobId','itemEId','thrownEntityId'): typ='EntityId'; desc='Entity id for a player, mob, item, or mesh entity.'
        elif lname in ('x','y','z','x1','y1','z1','x2','y2','z2','speed','volume','rate','damage','damageDealt','health','delta','amount','itemAmount','slotIndex','idx1','idx2','amt','duration','level','durationMs','craftTimes','time'): typ='number'; desc='Numeric value. Coordinates are block/world positions.'
        elif 'blockName' in lname or lname in ('fromBlock','toBlock','block','defaultBlock'): typ='string'; desc='Exact Bloxd block name. Use the Block Name Validator if unsure.'
        elif 'itemName' in lname or lname in ('withItem','throwableName'): typ='string'; desc='Exact item name as used by Bloxd.'
        elif lname in ('text','message','reason','command','soundName','effectName','optionName','setting','state','skinName','pose','weatherType','mobType','categoryKey','itemKey','nodeName','meshType','iconName','part','callbackName','key'): typ='string'; desc='Case-sensitive string key or name.'
        elif lname in ('pos1','pos2','position','rotation','[x, y, z]'): typ='number[]'; desc='Position/vector array, usually [x, y, z].'
        elif lname.startswith('{') or lname.endswith('Object') or lname.endswith('Opts?') or lname in ('styleOptions','itemAttributes?','recipesArray','params','optionsObject','shopItemConfig','particleOpts','posSettings?','defaultValue','value','meshOpts','scalingMap'): typ='object'; desc='Configuration object. Shape depends on the API method/type.'
        out.append({'name': name, 'type': typ, 'required': req, 'description': desc})
    return out

def example_for(name, sig, cat):
    if name.startswith('api.'):
        n=name[4:]
        if n=='setBlock': return '/* Code Block: turn this block into Gold */\napi.setBlock(thisPos[0], thisPos[1], thisPos[2], "Gold Block")\napi.log("Block forged at", thisPos)'
        if n=='setPosition': return '/* Teleport the triggering player upward */\nvar pos = api.getPosition(myId)\napi.setPosition(myId, pos[0], pos[1] + 10, pos[2])'
        if n=='sendMessage': return '/* Welcome message */\napi.sendMessage(myId, "Welcome to the forge!", { color: "orange" })'
        if n=='setClientOptions': return '/* Parkour preset */\napi.setClientOptions(myId, {\n  airJumpCount: 2,\n  bounciness: 0.5,\n  canClimbWalls: true\n})'
        if 'Mob' in cat or 'mob' in sig: return '/* World Code: spawn and tune a mob */\nvar mobId = api.attemptSpawnMob("Draugr", thisPos[0], thisPos[1] + 1, thisPos[2])\nif (mobId) {\n  api.setMobSetting(mobId, "displayName", "Forge Guardian")\n}'
        if 'Health' in cat: return '/* Heal the player safely */\nif (api.isAlive(myId)) {\n  api.applyHealthChange(myId, 20)\n  api.log("health", api.getHealth(myId))\n}'
        if 'Inventory' in cat: return '/* Give a reward */\napi.giveItem(myId, "Gold Bar", 3)\napi.sendMessage(myId, "Reward received!", { color: "cyan" })'
        return f'/* Bloxd example for {name} */\n{name}({", ".join([p["name"].replace("?","") for p in params_from_sig(sig)])})\napi.log("{name} executed")'
    # callback
    cb=name
    if cb=='tick': return '/* World Code only: throttle tick work */\nvar lastRun = 0\ntick = () => {\n  if (api.now() - lastRun < 1000) return\n  lastRun = api.now()\n  api.log("one second pulse")\n}'
    if cb=='onPlayerJoin': return '/* World Code: greet and configure */\nonPlayerJoin = (playerId) => {\n  api.sendMessage(playerId, "Welcome to BloxdForge!", { color: "cyan" })\n  api.setClientOption(playerId, "showKillfeed", true)\n}'
    return f'/* World Code callback */\n{sig.replace("{}", "{\n  api.log(\"'+cb+'\")\n}")}'

def debug_bullets(kind, name):
    base=['Use /* block comments */ only. Bloxd does not support // line comments.','Remember QuickJS is not a browser: no window, document, fetch, DOM, or setTimeout.','Check exact capitalization for block names, item names, client options, mob settings, and callback names.']
    if kind=='callback': base.insert(0,'Callbacks work in World Code only, not inside a one-shot Code Block.'); base.append('Return only documented strings/values such as preventChange or preventDamage when the callback supports them.')
    elif 'Client Option' in kind: base.insert(0,'Call setClientOption/setClientOptions after the player has joined and with a valid playerId.'); base.append('Validate value type: booleans, numbers, colors, objects, and strings are not interchangeable.')
    elif 'Mob Setting' in kind: base.insert(0,'Use a valid mobId for per-mob settings; use default settings for future mobs only.'); base.append('Some settings only affect newly spawned mobs or require physics/AI to be enabled.')
    else: base.insert(0,'Verify playerId/entityId is valid with api.checkValid or api.playerIsInGame before acting.'); base.append('If using in Code Blocks, variables reset every execution; use World Code/db for persistence.')
    return base[:5]

entries=[]
for line in api_methods_raw.strip().splitlines():
    sig,cat,desc,ret=line.split('|',3)
    name=sig.split('(')[0]
    params=params_from_sig(sig)
    entries.append({'id':re.sub(r'\W+','-',name).strip('-'),'name':name,'kind':'API Method','badge':'🔵','category':cat,'signature':sig,'description':desc,'params':params,'returns':ret,'example':example_for(name,sig,cat),'debug':debug_bullets('API Method',name),'related':[]})

api_names=[e['name'] for e in entries]
for e in entries:
    stem=e['name'].split('.')[-1].lower().replace('set','').replace('get','').replace('apply','').replace('clear','').replace('remove','')
    rel=[n for n in api_names if n!=e['name'] and (stem and stem in n.lower())][:5]
    e['related']=rel

for line in callbacks_raw.strip().splitlines():
    sig,desc,ret=line.split('|',2)
    name=sig.split('=')[0].strip()
    entries.append({'id':name,'name':name,'kind':'Callback','badge':'🟣','category':'World Code Callback','signature':sig,'description':desc,'params':params_from_sig(sig),'returns':ret,'example':example_for(name,sig,'Callback'),'debug':debug_bullets('callback',name),'related':['api.log','api.setCallbackValueFallback']})

for opt in [x.strip() for x in client_options.split(',') if x.strip()]:
    val='true' if opt.startswith(('can','show','use','hide','auto','creative','invincible','strict')) else '1'
    entries.append({'id':'option-'+opt,'name':opt,'kind':'Client Option','badge':'🟢','category':'Client Option','signature':f'api.setClientOption(playerId, "{opt}", value)','description':f'Client option controlling {opt}. Set per player with api.setClientOption or in bundles with api.setClientOptions.','params':[{'name':'playerId','type':'PlayerId','required':True,'description':'Player to configure.'},{'name':'optionName','type':'string','required':True,'description':f'Use exactly "{opt}".'},{'name':'value','type':'any','required':True,'description':'Value type depends on the option.'}], 'returns':'void','example':f'/* Set {opt} for the triggering player */\napi.setClientOption(myId, "{opt}", {val})','debug':debug_bullets('Client Option',opt),'related':['api.setClientOption','api.getClientOption','api.setClientOptions']})
for st in [x.strip() for x in mob_settings.split(',') if x.strip()]:
    val='true' if st.startswith(('can','is','hide','show','physics','nameTag')) else ('"Forge Mob"' if 'Name' in st or 'name' in st else '1')
    entries.append({'id':'mob-'+st,'name':st,'kind':'Mob Setting','badge':'🟡','category':'Mob Setting','signature':f'api.setMobSetting(mobId, "{st}", value)','description':f'Mob setting controlling {st}. Can be applied per mob or sometimes as a default by mob type.','params':[{'name':'mobId','type':'MobId','required':True,'description':'Spawned mob id.'},{'name':'setting','type':'string','required':True,'description':f'Use exactly "{st}".'},{'name':'value','type':'any','required':True,'description':'Value depends on setting.'}], 'returns':'void','example':f'/* Tune a spawned mob */\nvar mobId = api.attemptSpawnMob("Draugr", thisPos[0], thisPos[1], thisPos[2])\nif (mobId) api.setMobSetting(mobId, "{st}", {val})','debug':debug_bullets('Mob Setting',st),'related':['api.setMobSetting','api.getMobSetting','api.setDefaultMobSetting']})
for state in ai_states:
    entries.append({'id':'ai-'+state,'name':state,'kind':'Mob AI State','badge':'🟡','category':'Mob AI State','signature':f'api.setMobAiState(mobId, "{state}", params)','description':f'AI state "{state}" for api.setMobAiState.','params':[{'name':'mobId','type':'MobId','required':True,'description':'Spawned mob id.'},{'name':'state','type':'string','required':True,'description':state},{'name':'params','type':'object','required':False,'description':'State-specific parameters.'}], 'returns':'void','example':f'api.setMobAiState(mobId, "{state}", {{}})','debug':debug_bullets('Mob Setting',state),'related':['api.setMobAiState','api.getMobAiState']})
for typ in [x.strip() for x in types.split(',') if x.strip()]:
    entries.append({'id':'type-'+re.sub(r'\W+','-',typ),'name':typ,'kind':'Type/Schema','badge':'🔴','category':'Type/Schema','signature':typ,'description':f'Bloxd Code API type/schema: {typ}. Use this as the expected shape for relevant API parameters or callback values.','params':[],'returns':'type/schema','example':f'/* Example use of {typ} */\napi.log("Refer to {typ} shape in the relevant API method.")','debug':['Match the object shape expected by the API method.','Do not rely on browser classes or DOM types.','Log the value with api.log to inspect runtime shape.'],'related':['api.log']})

# add snippets examples entries
snippets=[
 {'title':'Parkour Launch Pad','tag':'Code Block','author':'ForgeBot','desc':'Launch the player when they press a code board.','code':'/* Code Block */\napi.setVelocity(myId, 0, 18, 0)\napi.sendFlyingMiddleMessage(myId, ["BOOST"], 80)'},
 {'title':'World Join Kit','tag':'World Code','author':'NeonAdmin','desc':'Give new players starter gear and UI options.','code':'onPlayerJoin = (playerId) => {\n  api.giveItem(playerId, "Wood Sword", 1)\n  api.setClientOptions(playerId, { showKillfeed: true, airJumpCount: 1 })\n  api.sendMessage(playerId, "Welcome!", { color: "cyan" })\n}'},
 {'title':'Anti-Grief Bedrock Guard','tag':'World Code','author':'BlockWarden','desc':'Stops players from breaking protected blocks.','code':'onPlayerChangeBlock = (playerId, x, y, z, fromBlock, toBlock) => {\n  if (fromBlock === "Bedrock") {\n    api.sendMessage(playerId, "Protected.", { color: "red" })\n    return "preventChange"\n  }\n}'},
 {'title':'Forge Guardian Spawner','tag':'Code Block','author':'MobSmith','desc':'Spawns and customizes a guardian mob.','code':'var mobId = api.attemptSpawnMob("Draugr", thisPos[0], thisPos[1] + 1, thisPos[2])\nif (mobId) {\n  api.setMobSetting(mobId, "displayName", "Forge Guardian")\n  api.setMobSetting(mobId, "maxHealth", 300)\n}'}]

blocks=[]
try:
    blocks=Path('research/BLOCK_NAMES.txt').read_text().splitlines()[:900]
except Exception:
    blocks=['Grass Block','Stone','Gold Block','Bedrock','Air']
blocks=[b.strip() for b in blocks if b.strip() and not b.startswith('#')]

DATA={'entries':entries,'snippets':snippets,'blocks':blocks,'counts':{'api':sum(1 for e in entries if e['kind']=='API Method'),'callbacks':sum(1 for e in entries if e['kind']=='Callback'),'options':sum(1 for e in entries if e['kind']=='Client Option'),'mobs':sum(1 for e in entries if e['kind'] in ('Mob Setting','Mob AI State')),'types':sum(1 for e in entries if e['kind']=='Type/Schema')}}
Path('data.json').write_text(json.dumps(DATA,indent=2))
print(DATA['counts'], len(entries))
