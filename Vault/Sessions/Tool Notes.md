# Tool notes (shared by Claude and Codex)

General tool traps, carried over from earlier work on this PC. Facts may go stale: check before relying on one. Add new traps and preferences here.

## Creator's preferences
- UI is mocked up in Figma first and approved, then built in Roblox. The file link and look go in `UI/UI Style and Figma Mockups.md`. When asked for UI mockups, stick to UI; record gaps as open questions instead of designing game systems.
- New 3D models: start from the closest build script, stop after 2 or 3 render rounds and send the compare sheet. Per model only check it equips or spawns; do multi-angle captures and notes once per batch. Parallel sessions only for 3 or more independent models. Live Blender MCP editing is not the main workflow.
- The downloaded art pipelines (`Downloads\roblox-art-pipeline`, `Downloads\Picture-to-Roblox-Model-by-fwjelaa`) are reference only, not rules. Credit fwjelaa if their work is shared.
- Our scripts and exports live in `Art/`, never inside a downloaded kit. Animations: `Art/animations/anims` and `out`, built with `py -3 Art/animations/make.py make <Name>`.
- UI references: `Desktop\Dev\Tools\roblox ui references` and `Desktop\Dev\Tools\UI-Icon-Pack` (guidance only). `lando-stud-ui-pack` is paid: never ship it.
- New design notes go in `Vault/`; glob for a note before editing, the creator moves them. Design sections are in `Design/`.

## Python, files, shell
- `python` fails; use `py -3`.
- Code is LF, vault notes are mostly CRLF. Python text mode converts, so edit in bytes mode and assert each replacement matched.
- Git Bash: use `rm -f` (plain `rm` hangs); `>|` to overwrite (noclobber is on).
- Change entries: take the number from a listing in the same script that writes the file.

## Blender and uploads
- Blender 5.3: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Build with `py -3 Art/kit/make.py <Name> [--bake]`.
- One GPU bake at a time; a second headless Blender crashes (0xC0000005) or hangs both, plain renders too (2026-12-22: ten minutes, no picture, and the first was still stuck after the second was stopped). Check for running `blender.exe`, or set `DSART_CPU=1`. On "Out of memory" check the GLB timestamp and rerun.
- Renders can also crash alone with plenty of memory free: "Unknown HIP error value in HIP queue enqueue", or 0xC0000005 inside `amdhip64_6.dll` or `hiprt`. That is the graphics driver, not the scene. `DSART_CPU=1` gets round it, at about 5 to 15 seconds a preview picture (2026-12-22).
- Upload ids are recorded in `Art/assets.json`. The `Art` folder is approved for Studio upload; never copy files elsewhere to get round an approval.
- Upload models one at a time, or textures stay white. Fix: re-save each PNG with different bytes (Pillow `PngInfo.add_text`), upload as Images, set on the same meshes. Treat this as a normal step after a model insert.
- Changing a SurfaceAppearance map makes Studio upload a new TexturePack, which can be refused (429, "Rate limit exceeded") and leave `TexturePack` empty. Scripts can't read it; `inspect_instance` can. Change one part, set all maps on an unparented clone, check the property, then clone the result to other copies. Putting the old maps back reuses the old pack without an upload. After a 429, wait for the reset time in Studio's log, then set `ColorMap` to empty and back on one part: that filled three refused packs on 2026-12-22. The reset is only a second or two away: a two-minute wait was refused again, and a new try about 5 seconds after each refusal went through on the third. Emptying `ColorMap` asks for a pack too (one without the colour), so wait about 9 seconds before putting it back; if a second round gives the same `TexturePack` id, it is the full one. Check this before saving new maps: Studio can draw them while the pack is missing. On 2026-12-21 several new packs logged "No asset content representation found"; the parts still drew from their separate maps, so don't rebuild anything for that error alone. It comes and goes for a day or more after the pack is made (longest seen: about 33 hours, pack 112664764847882), while Open Cloud already says Approved and Active: Studio's logs of 2026-12-23 show it for 15 older uploads (10 of them listed as packs in `assets.json`), two of them still 24 hours after upload, and for none of those since.
- GLB import adds an all-metal MetalnessMap (clear it) and turns the model 180 degrees: Blender (x, y, z) lands at Roblox (-x, z, y).
- A skinned GLB arrives with Bones under a part called `RootPart`. Clips play on Bones, but the hips only move if the Bone above `LowerTorso` is called `HumanoidRootPart`; otherwise their position is dropped without a warning. Swap the importer's Motor6Ds for WeldConstraints, or a mesh with a bone's name moves twice.
- **A whole R15 character through `open_cloud_invoke` (2026-12-25, tall guard):** a GLB with 15 skinned meshes named `<Part>_Geo` and unrotated bones `Root > HumanoidRootNode > LowerTorso > ...` arrives as a complete R15 rig, with no Bones: Humanoid, HumanoidRootPart, HipHeight, RigAttachments and AnimationConstraint joints (not Motor6Ds). The parts bend smoothly into each other. Missing: the Animator, the grips and the hat point (`Art/kit/rig15_place.luau`). A stored model's `TexturePack` stays empty until a copy has been drawn in Workspace.
- **Roblox simplifies a mesh from a few studs away, and thin painted lines on it break up** (round guard's smile, 2026-12-25). It looked right in Blender and within about 2 studs, and broken at 4 and more, even with `RenderFidelity` Precise. Model such a line as a thin shape, and look at every face from 2, 4 and 10 studs.
- **The R15 clips 507777826 (walk) and 507767714 (run) move the hips about 0.65 studs up and down on any body.** Feet then float and sink; `Workspace.Retargeting` = Enabled did not change it. Measure the lowest shoe point while he moves, not only standing. The newer 913402848 (walk) keeps the tall guard's feet on the floor, but holds the arms close, inside a wide belly.
- `get_permissions` can list old upload folders: `BananaHeist/Art` was missing on 2026-12-25 after the creator added it, but the upload worked.
- Check a clip in Edit with numbers: `Play(0, 1, 0)`, set `TimePosition`, `Animator:StepAnimations(0)`, then read each Bone's `TransformedWorldCFrame`.
- One skin can hold at least 97 Bones: and uploads and plays right. On a part's top face, a rising `Texture.OffsetStudsV` slides the picture towards the part's back (+Z); use a speed below nought for the other way.
- A re-uploaded GLB has a new UV layout: swap the whole MeshPart, never only the maps.
- A ViewportFrame draws vertex colour alpha 0 as see-through; the 3D world ignores it. Pieces joined onto Roblox's clothing template get alpha 0 from its colour layer, so remove colour attributes before export. Client code can't make an EditableMesh in Play here (experience security setting); Edit can.
- `upload_image` takes only http(s) URLs; a local PNG goes through `open_cloud_invoke` POST `/assets/v1/assets`.
- Animation `.rbxmx` uploads need `contentType: "model/x-rbxm"`.
- Try a clip on the real rig without uploading it: in Play, on the Client, build the KeyframeSequence and call `KeyframeSequenceProvider:RegisterKeyframeSequence`. The temporary id it returns plays until Play stops.
- Video cutting: CapCut's `ffmpeg.exe` (`%LOCALAPPDATA%/CapCut/Apps/<version>/`) reads and crops, but its H.264 encoder writes empty files here. Export JPG frames, then encode them with headless Blender.
- `insert_asset` rotates the model to face the camera: lay parts out from stats.json pivots.

## Gear, meshes, clothing
- Check fit and animation on the standard body first.
- Accessories with extra parts (such as a cuff): join each part to the Handle with a `Weld`, not a `WeldConstraint`. With the constraint the extra parts stayed hundreds of studs away while worn.
- Head pieces stay above 1.08 studs below the head's HatAttachment.
- Clothing template: `Art/vendor/roblox-templates/extracted/Combined-Template.blend` (open with `--disable-autoexec`); shared steps `Art/kit/clothing.py`. Tops attach at BodyFrontAttachment, bottoms at WaistCenterAttachment; WrapLayer order pants 2, shirt 3, straps 8. Enable AutoSkin. Rigid gear sized on the template needs about 1.5x.
- Walk-in meshes need opaque, non-shadow collision slabs about 0.1 thick hidden inside the walls, or the camera goes through.

## Studio and playtests

- StreamingEnabled is on: client code must use DescendantAdded/Removing (or Atomic models), not read parts once. Test far-off areas by travelling there.
- `rojo serve` (in `Game/`) stops when the session that started it closes. Before a playtest, check Studio's copy of an edited script has the change.
- An edit that never reaches Studio while `rojo serve` runs: capture Rojo's panel (`list_plugin_guis`, `capture_plugin_gui`). It can be waiting for "Accept" on a delete, and holds every other edit until then. The tools can't press it; check what it deletes, then ask the creator.
- A Rojo "Ref can not be encoded" loop floods Output: reconnect Rojo. Don't dump the console while it runs. A single one as Play starts did no harm on 2026-12-21 (Studio's scripts matched the disk exactly); the plugin's two-way sync is on, the likely source.
- **Blank captures (only the view cube): first check whether Studio's window is minimized**. Studio draws nothing then. Ask the creator to open the window; it can sit behind others, and no restart is needed. If it is open and still blank, ask them to click the 3D viewport, or check with numbers. Take Edit pictures before playtesting.
- A `UDim2` offset keeps whole numbers only, so 1.35 becomes 1. To keep a 1 px line visible under a UIScale below 1, give it a `UISizeConstraint` with a MinSize of 1 / scale.
- A button, or any plate, with AutomaticSize stretches when it has a decoration layer drawn over it. Give it a set width. In the phone emulator, simulated clicks can all land in the middle of the screen: open the screen on desktop, then switch to the phone.
- A label with AutomaticSize keeps the width it measured while a UIScale was still growing, a few px short at the end. With `TextTruncate` on, its words are then cut ("Look…"). Turn truncation on after the tween.
- On touch, Roblox shows a ScrollingFrame's bar only while a finger scrolls. For one that stays, draw your own.
- UI drawn in Edit for a picture goes in StarterGui (`Archivable` false, deleted after): captures no longer show CoreGui (2026-12-22).
- A new SurfaceAppearance looks white at first, sometimes for minutes; test an image with a temporary Part and Decal. `PreloadAsync` in Edit proves nothing.
- For captures of far or dark areas, park `CurrentCamera` first, wait about 6 s, and use temporary lights in a `TEMP_` folder. Restore any Lighting changes.
- `execute_luau` `require` gets a fresh copy of a module; specs must require clones.
- `execute_luau` puts the camera type back when it ends. If a call is still running when a cutscene finishes, the camera stays scripted and prompts stay off. Use short calls around cutscenes; to recover, set `CameraType` to Custom from a `task.delay` that fires after the call ends.
- After a camera cut of about 200 studs or more, local lamps stay dark for about 1 s, and up to about 4.5 s the first time a place is seen (Studio, 2026-12-22). A full-screen cover does not stop them lighting: put the camera there early, behind it. Each jump in a session is quicker (4.3, 2.2, 2.2, 1.4, 1.1 s), and lamps far from `Camera.Focus` stay off, so test a cutscene's opening as the first jump after pressing Play.
- `$TEMP` is shared by every session. Keep your scripts in your own scratchpad folder, with your own names: another session's old `log.py` was run by mistake on 2026-12-22 (it stopped before writing anything).
- BillboardGuis with AlwaysOnTop do not draw in Play captures (tested 2026-12-25, plain labels too; not compared with the real window). For a tag seen through walls, draw it in a ScreenGui with `DeviceSafeInsets` at `Camera:WorldToViewportPoint`: that is the same origin, also on a notched phone.
- `StudioTestService` test windows are listed as "responsive: false" but still answer. They always start as desktop; set the device per window from its Client.
- `GetPartBoundsInBox`, raycasts and other spatial queries skip parts with CanQuery off (often small props). To check overlaps, go through the parts and measure the distance (Map Building, 2026-12-22).
- Undo from a script doesn't work: keep templates instead of destroying originals.
- `Terrain:ReplaceMaterial` changed only 9 of 19 matching cells in a small box (2026-12-21). Use `ReadVoxels` and `WriteVoxels` with the same occupancies, then count the result. A material change also shifts the drawn surface slightly.
- Simulated clicks don't fire `Tool.Activated` (use `tool:Activate()`); `user_mouse_input` y is below the 58 px top bar.
- On the iPhone 13 landscape emulator (844×390, camera viewport 749×389), `user_mouse_input` needs +47 px in x relative to a GuiObject centre. Confirm with `UserInputService.InputBegan` before testing (the iPhone 7 667×375 case did not need the offset). Raw camera world-point projection on a full-screen GUI uses `WorldToScreenPoint` minus that GUI's `AbsolutePosition`. Injected D-pad via keyboard tool reported KeyboardAndMouse with zero connected gamepads, so do not count that as physical controller verification.
- **Emulated controller in Studio:** open the Controller Emulator (`open_plugin`, `ControlsEmulator`, `Toggle`, `Feature`, `Standalone`) **before** Play, and the game starts in the controller layout; opened during Play it doesn't switch. Click its picture with `user_mouse_input` and its `plugin_gui_id`; keys sent to it do nothing. Don't drag a stick: it jams until Play restarts. The window keeps its scroll position between Plays and the wheel's step varies: capture it (`capture_plugin_gui`) before clicking. The first press of a Play can do nothing in the game: it only gives the game window focus, and play is blocked without it (`LocalGameplayBlockReason` = WindowFocus).
- **Studio in Edit is not a free Studio (2026-12-24):** two sessions started Plays over each other. Start one only after the other session has said "Studio free", and check that the save in the Play is yours before you press anything.
- `execute_luau` on the Client puts the camera type back to what it was when the call began. A call that begins during loading or a scene leaves the camera stuck: wait outside the call, or set it to Custom from a `task.delay`.
- Judge EmissiveStrength only on an uploaded mask, not an in-memory EditableImage.
- Saving the place adds a Team Create version and never publishes: save once, at the end of a task. Versions can also appear by themselves about every 4 minutes (v599 to v603, 2026-12-21, no save request in Studio's log), so one may hold half-done work: use the version your own save returned.
- **Saving fails with "Internal server error" after the computer slept (2026-12-27):** Studio had lost its Team Create link: `game:FindService("NetworkClient")` had 0 children instead of 1, and Play did not show new edits. Nothing done in that window is kept. Close and reopen the place (ask the creator first), then check the contents and Rojo.


## Filming a few seconds of Play (Coding, 2026-12-22)

`screen_capture` is too slow for timing. In the Client, call `CaptureService:CaptureScreenshot` every 0.33 s, put each returned id in an ImageLabel in a hidden grid (with its time), show the grid afterwards and take one `screen_capture`. A script can't read those pictures' pixels. A scripted camera must also set `Camera.Focus` every frame, or lamps far from the character never light. Each Play gives only one true first visit to a place.
