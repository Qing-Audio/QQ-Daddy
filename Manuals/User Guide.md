# QQ Daddy 1.5.54 User Guide

**Sustains and CC**　See Agent chapter 03. Use instrument.audition once for the complete phrase and its tail. Supply notes and CC or read a saved CPR / NPR instrument range. Check VST3 mappings and listen for the patch response.

Edit track names, level, pan, notes, locators and audio clips in a saved Live Arrangement. Relink media and preview up to 30 seconds on one audio track. Export to ALS requires a fixed-tempo 4/4 template saved by Live with one unlooped clip per track and Warp off for audio. Include Samples. Preview applies clip gain and linear fades before devices, sends and mixing. Warp uses resampling. Session and Groove are excluded. File checks only. Reopen in Live to verify.


**REAPER live control (experimental)**　For an open REAPER 7 project, check host_status. Use reaper_live_setup once to prepare the bundled Lua file, load it into the REAPER action list, then run that action when needed. Use reaper_live_read before changing levels, pan, mute, solo, transport or track FX. Check the result. Nothing is saved automatically. End with reaper_live_close. See Agent guide 20.

**REAPER project editing**　Create or edit a saved RPP copy. Supports tracks, items, volume, pan, mute, solo, fades, basic envelopes, independent embedded MIDI notes, CC curves and pitch bends. The separate reaper.fx command uses local REAPER to add and reload scanned VST instruments and effects or adjust exposed parameters. Shared sources, multiple takes and complex automation have limits. See Agent guide 16.

**REAPER master render**　Give your Agent a saved .rpp, a time range and a new WAV name. An installed copy of REAPER renders a temporary project in a separate process. QQ Daddy checks the 24-bit stereo file and its frame count. Rendering normally takes one pass. If an extension fails to load, QQ Daddy tries an isolated copy and warns that the sound may differ. The source stays intact. Extend the range for effect tails. Save before rendering and verify instrument and effect playback separately.

**Cubase / Nuendo Pattern events**　QQ Daddy can list placements and lengths. It cannot expand Pattern steps to notes. Check the partial transfer report for affected tracks. To keep those notes, convert events to MIDI parts in a separate Cubase project copy, save and transfer again.

Missing expression or pedal changes after import? Give your agent the saved CPR/NPR to keep, a separate reference with intact MIDI controllers (CC), and the tracks to repair. Since 1.5.19 both editions can recover just the missing points offline, even across split or joined parts, if notes match uniquely and parts are independent and non-overlapping. The agent saves a new copy, keeping existing CC, instruments and output routing. Conflicts or suspected moved points stop the operation. A trusted reference is required. See guide 14, sections 5 and 6 in the Agent ZIP. New plain MIDI tracks converted from DAWproject use the event channel or Any for mixed channels. Check fixed outputs on existing tracks during playback and export.

Starting in 1.5.17, an agent can create, copy and move ordinary MIDI parts on supported tracks in saved Cubase or Nuendo projects. It can also add notes and CC points inside independent parts. Specify the track and range. Changes go to a new sibling file. Shared or trimmed parts may be unsupported. Guide 14 includes a practice project and an optional local count comparison. No report is uploaded. Verify timing and sound in the DAW even if counts match.

For saved Cubase and Nuendo projects, give your agent the matching ZIP, identify the track, specify a new name or MIDI CC points, and choose a new file. This workflow needs no DAW or MIDI Remote connection. The exercise in guide 13 checks duplicate track names and reads back CC data. Check playback in the DAW before delivery.

Cubase 12 compatibility is experimental. Select an instrument track with a loaded sound. Ask the agent to run `cubase12_read.py` from the ZIP. Mapped labels can differ from the actual controls. Confirm the control before editing, check its value and verify the file separately after saving.

Use `plugin_display` with `history` to check a shared recording or `effect` to audition an independent saved state without live access. Use `prefer_history` only when a separate reproduction is explicitly wanted if the graph is missing. Missing measurements are unknown.

For a full Cubase mix, check the project, locators and file name first. In File → Export → Audio Mixdown, select a single output bus and Locators. If the button says Start Queue Export, collapse the queue and confirm Export Audio before proceeding. After Cubase finishes, check WAV or MP3 duration, channels, peak and file integrity. A single-track preview cannot verify a full mix.

Check the saved stereo output, insert order and last active plug-in. Ask the agent to verify the exact name of the final limiter. This checks saved settings only. The isolated Cubase 14 experiment requires a visible host, a prepared preset and MIDI Remote. Use manual single export if the host is busy or any folder, adapter or queue check fails.

Windows Cubase Pro 14.0.41 triggered a single native mixdown via MIDI Remote in an isolated test. Use one Stereo Out, Locators, 48 kHz 24-bit interleaved WAV, a visible dialog and a verified empty, collapsed queue. The Windows check depends on a measured Chinese layout. Native export on Mac is pending host verification. Release Alt or Option, including voice dictation hotkeys, before starting. With permission and a verified empty queue, the Agent can temporarily collapse the list. An already collapsed view stays untouched. The original expanded view is restored after the dedicated host exits. Keep existing jobs and stop if the settings cannot be verified.

Agent ZIP · 10 · `prepare_single` → `review_single` → `submit_single` → `collect` · `cubase_mixdown_native` · `open_dialog` · `cubase_mixdown.py` · `mixdown.preflight` / `mixdown.verify` · `cubase_mixdown_preflight`

Use plugin_history_list to identify an explicitly shared Qing Audio instance. Ask for native history first. Replay to verify sound after recalculation. Both editions include chapter 09 in the Agent ZIP.

## See the effect and hear the difference on Windows and macOS

Give the matching 请把这个喂给agent.zip to each chat after updating and to each new chat. Ask the agent to check the installed version. Use the offline CLI first for saved project edits.

> Read chapter 08 of the ZIP. Compare three seconds of my saved lead vocal starting at 30 seconds. Use the original settings for A and my requested changes for B. Show the effect editor, let me hear both passes and keep the project unchanged.

Full and Lite support render_display via local MCP. It captures an installed and authorized stereo VST3 in an isolated offline instance. No running DAW or loopMIDI is required. The images cannot show live edits or previous frozen history. If a frame is missing, check the available audio and parameter values. See the [illustrated guide](用户使用说明书.html#effect-display).

An agent can inspect the VST3 instrument state saved on a Cubase or Nuendo instrument track and write changes to a new project or preset. Give the agent the saved project path, track name and desired change. A dedicated MIDI Remote connection exposes the selected instrument track in a running host.

### Editing note velocity in the ARA editor

Click **Vel.** below the piano keyboard to show or hide the lane. Drag its top edge to resize it. Each bar lines up with a note onset. Click at that horizontal position to set its velocity immediately from 1 to 127. For notes in a chord that start together, select the desired note in the roll first.

Hold Ctrl+Shift over an editable note. When the speaker cursor appears, drag up or down to adjust velocity. Each click or completed drag is one undo step. On Windows use Ctrl+Z to undo and Ctrl+Shift+Z to redo. Reopening the editor in the same project session retains the most recent 48 edits for that audio modification.

For project transfer, select the input and output formats separately. Choose a file for a single-file project or choose the session directory for a folder-based project. The conversion report lists settings the destination can represent and items requiring review.

### Piano roll navigation and host shortcuts

The original audio and guide piano controls sit to the left of the piano roll. Each has a level knob and an editable dB readout. Lit buttons indicate the audible sources. When both are lit, you hear their mix. Each track remembers its switches and levels. An ARA document can analyse two independent audio events at once. Further events run in the order requested. Switch tracks to edit another score or view its progress.

Click a note to select and audition it. Click empty space to move the project cursor, or drag across empty space to select notes. Click Overview for the entire score, then Restore to return to the previous time and pitch range.

The host can receive its metronome, copy, paste and save shortcuts while you adjust the monitor levels. Undo and redo within QQ Daddy edit the score with Ctrl+Z and Ctrl+Shift+Z on Windows or Command+Z and Command+Shift+Z on macOS. While typing a dB value, the text field uses the system text-editing shortcuts.

## Start from Home

| Workspace | Use it to |
| --- | --- |
| **Audio to MIDI** | Transcribe a WAV into MIDI, review it against the project beat grid or open a saved QQ score. QQ Daddy includes its own offline inference path. A computer without the original Prism software can analyze new recordings. |
| **Project transfer** | Transfer saved ACE Studio, Cubase and Nuendo projects. This page is called **迁徙工程** in the Chinese interface. |
| **Stem separation** | Split a drum recording, a full song or vocals into separate WAV or MP3 files. |

Each page returns to Home. The controls at the top right switch languages and themes.

## Separate a recording

Choose a category and model, drop or browse for a WAV or MP3. The output defaults to Same as input. You can also select WAV or MP3. Then click **Start**. Use **Cancel** to stop a job in progress. **Auto** tries available acceleration and can fall back to CPU. Select **CPU** or **GPU** to explicitly request a device. If a forced GPU cannot run the model, select CPU.

| Task | Model or workflow | Outputs |
| --- | --- | --- |
| Drum kit | MDX23C five or six | Five drum parts, or six with separate Ride and Crash |
| Full song | BS-RoFormer FT (four), SW or Demucs (six) | Vocals, drums, bass, other. The six-stem models also separate guitar and piano. |
| Vocals and instrumental | Big Beta 5e, Inst v2, Duality v2 | All vocals and instrumental |
| Karaoke | aufr33 / viperx or the two-pass workflow | Lead and karaoke, or independent lead, backing and instrumental |
| Film | BandIt+ | Dialogue, music and effects |
| Other | Reverb, echo, noise, crowd, breaths, vocal timbres or stereo similarity | Choose a model and hover to see its outputs |

All models offer 32-bit float WAV for editing or MP3 for sharing. MP3 is re-encoded and may use a different bit rate. Output is checked for matching sample rate, channel count and decoded frame count. `2 Drums.wav` produces a sibling folder named `2 Drums` by default. Later runs use `2 Drums (2)`, `2 Drums (3)` and so on. Align both renders to the same starting position to audition their differences.

## Arrange folder tracks and drum stems

Use the background `track_tree` operation to read folders, track order, track IDs and recognized channel mute states. `create_project` accepts nested tracks such as `{"type":"folder","name":"Suno stems","children":[]}`. `arrange_tracks` moves existing tracks, orders the children, renames folders, and mutes audio channels. It saves a new project of the same native type. Use the IDs and SHA-256 from the current file to distinguish duplicate track names.

Choose WAV for track attachment. An agent can call `drums.split` to separate a recording, then `drums.attach` to position those WAVs in a project. Identify the original drum track and the stem folder. QQ Daddy mutes that track and creates a sibling folder of the same name. The five or six new tracks follow the starts, source offsets and lengths of the original events. Keep the original and separated audio accessible to the project.

## Transfer a project yourself or ask an agent

When creating an ACE project from a CPR or NPR, QQ Daddy reads the active tempo and time-signature maps. A step change gets an extra point just before the jump to hold the previous BPM. MIDI notes retain their musical positions. Reference audio retains its source file and position in seconds. Fixed-tempo projects use their saved fixed BPM. Conversion reports curves that cannot be reconciled with the source time positions.

Open **QQ Daddy** from the desktop and choose **Project transfer**. The project transfer guide is available on first launch. Select **Don't show this at startup** to go straight to the window next time. Click **?** in the top right to reopen the guide or clear the checkbox to bring it back at startup. Drop in a saved project, choose an output format and click **Convert**. The output folder defaults to the source folder and can be changed.

| Source | Available output |
| --- | --- |
| ACE Studio project `.acep` | Cubase `.cpr`, Nuendo `.npr` or Steinberg track archive `.xml` |
| `.cpr`, `.npr` or a selected-track `.xml` archive | ACE Studio project `.acep` |

CPR and NPR open directly in their DAW. In Cubase or Nuendo, choose **File → Import → Track Archive** to add XML tracks to an existing project using its color palette. Projects reference the original media. The conversion report covers markers, fades, plug-ins, routing and automation for that project.

### Cross-DAW transfers and control

RPP transfers to and from CPR, NPR, MIDI and DAWproject can carry supported channel data, 7-bit CC and pitch bends. Simple volume and pan automation transfers between RPP and DAWproject only. Eligible Logic projects can send arrangement, tempo, meters and local audio to CPR or NPR. Read-only support covers d109 and certain older d009 arrangements. QQ Daddy checks the full tempo map against saved time anchors. You can inspect recognized regions while an initial tempo or a mute conflict is pending. Unresolved entries block export. Keep Logic附加记录.json when present. Its score markers and note attachments have not been applied to the target. AU field inspection is available separately. Check unknown positions, channel mismatches and missing media before converting. Plugin sounds are not transferred automatically. CPR and NPR exports to Logic support eligible stepped tempos and meters. File round trips preserve supported notes, 7-bit CC, 14-bit pitch bends and channels, including control-only tracks. Mixed-event regions are read-only. For supported Logic arrangements exported to CPR or NPR, the report compares events inside regions with those read back from the target. Unresolved rows default to placeholders and flag a partial transfer. Use logic_stacks in the desktop CLI to turn confirmed track ranges into ordinary folders and verify nesting. Check host_review for muted events and MIDI channels, then verify instruments and monitoring. Stack bus routing is not recreated. The bundled checker can compare a prior report from the same saved project. Use logic.verify_transfer to compare an existing CPR or NPR with the saved Logic arrangement. Check track names, MIDI part boundaries, mutes and event assignments, audio timing, PCM content, tempo and meter. Unavailable media are flagged separately. See guide 19 in the Agent ZIP. Review skipped items, reopen and audition in the target host.

When moving supported Logic arrangements into Cubase or Nuendo, QQ Daddy converts audio at a different sample rate into separate copies at the new project rate. Original media and timeline positions are preserved. If an older transfer plays too fast, transfer again from the original Logic project.

Live control of Studio One and Fender Studio Pro is experimental. Follow chapter 17 in the Agent ZIP. Use a dedicated Mackie Control device receiving from QQ Daddy SO To DAW and sending to QQ Daddy SO From DAW. Check the project, active bank of eight, names and automation write state first. Only simulated feedback has been tested. File conversion needs no ports.

### Studio One and Fender Studio Pro native songs

For MIDI, CPR, NPR, RPP, DAWproject, ACEP or WAV, choose **Studio One / Fender Studio Pro (.song) · MIDI + WAV** and select a clean, host-saved .song template on conversion. Match one instrument track per source track with notes, in order. Use one independent MusicPart starting at beat zero on each track. Verify Project.song in the host. Templates can be reused.

Edit notes, track mutes, simple clip positions, lengths and fade durations in a new .song copy. Supported constant-tempo 4/4 songs can change tempo. For notes and simple WAV imports use a host-saved .song template with a single independent WAV placeholder per audio track, in order. Deliver Project.song with Media. Exports to CPR, NPR, RPP or DAWproject can retain matching local WAV references inside the project folder, timing, simple fade lengths and audio track mutes. Check skipped items. Rebuild plug-ins, complex curves and routing separately. See chapter 15 of the Agent ZIP for template preparation. Check the saved file, then reopen in the DAW.

On a saved CPR or NPR copy, inspect arranger sections, edit supported sections, and add, remove, move or rename point markers. Playback order and range marker writing are excluded. See chapter 04 of the Agent ZIP.

### Audio from ACE

For **Studio One** or **Fender Studio Pro**, choose **Steinberg track archive (.xml)** in QQ Daddy.

- In Studio One, choose **File → Open** and select the exported XML. [PreSonus import instructions](https://support.presonus.com/hc/en-us/articles/210044053-Studio-One-Can-I-open-projects-from-another-DAW-in-Studio-One)
- In Fender Studio Pro, drop the XML into the **Import Files** template. [Fender Studio Pro manual, Import Files](https://downloads.ctfassets.net/mdpgzc1lmx9t/4a95Tj0SfvdaC3VC5IvVMG/7c6732e98c4f8b6b097f7907982d88a6/UM_Fender-Studio-Pro_EN.pdf)

Both vendors document support for importing this archive format. QQ Daddy exports still need testing in both applications for fades, marker colors and VST3 plug-in states. Transfers from either application back to ACE also await testing.

You can also ask an agent to “convert this ACE project to Nuendo and save it next to the source.” An agent with local command access can run `QQ Daddy CLI.exe` from the installation folder. The CLI and window use the same converter. The transfer window and all three DAWs can stay closed. Supported settings in saved projects are also accessible through the CLI.

In PowerShell, the following command writes the result next to the source file. Adjust the first line if you installed QQ Daddy elsewhere.

```powershell
$qq = 'D:\Program Files\QQ Daddy\QQ Daddy CLI.exe'
& $qq --source 'D:\Music\Score.acep' --format npr
```

An agent can send a UTF-8 JSON request on standard input with `--project-api -` or save the request as `request.json` and run `& $qq --project-api request.json`. Standard output contains one JSON receipt. Read `result.project` for CPR/NPR, `result.ace_project` for ACEP or `result.xml` for a track archive. The optional `output_dir` selects a different destination folder. On failure the CLI returns a nonzero exit code and an `error` message.

```json
{"op":"transfer","source":"D:/Music/Score.acep","format":"npr"}
```

## Review an edit

Open `QQ Review.cpr` in Cubase 14 or `QQ Review.npr` in Nuendo 14. QQ Audio references the original WAV. QQ MIDI contains the notes as they were when the project was generated. Double-click the audio event to open the QQ Daddy ARA editor. If a port is unavailable, assign Stereo Out to your monitoring outputs.

You can also double-click an existing `Review.qqscore`. Saved scores can be opened, edited and exported offline. The local `Review.html` is a browser snapshot of the original export.

## Compare original Prism with QQ Daddy in one click

Choose **Audio to MIDI** on the home screen. Drop an audio file into the piano roll or click to choose one. After recognition, edit the notes, compare your edits to the original take, and use **Save MIDI** or **Drag MIDI** to export. **Open…** also opens an existing score. Bundled examples are in `Examples/Prism AB` in the installation folder.

| Example | A · Original Prism | B · QQ Daddy | Listen for |
| --- | ---: | ---: | --- |
| Chords with tempo changes, about 12 seconds | 42 notes | 44 notes | Staggered attacks and the release of individual chord notes. |
| Recorded rock guitar solo, 16 seconds | 43 notes | 63 notes | Extra octave notes around individual attacks. |

With the original Prism installed, use **Generate Prism A** inside the editor, then click A/B to switch takes. Both takes use the same piano roll gestures, context menu and shortcuts. Each keeps its own edits and undo history. **Compare original** and **Restore original** use the original notes for the active take. Piano monitoring, MIDI drag and MIDI export use the edited notes on that take.

The guitar example uses seconds 2–18 of the GuitarSet 1.1.0 microphone recording by Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye and Juan P. Bello. The excerpt retains the recorded samples and adds two machine transcriptions. [Source recording and authors](https://doi.org/10.5281/zenodo.3371780) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## The piano roll

- In the floating ARA editor, hover over its right edge, bottom edge or lower-right grip. The pointer shows which direction you can drag. The shortcut dialog and monitor panel follow the selected Dark or Light theme.
- The bar ruler, waveform, saved PITCH intensities and edited MIDI share one time axis. Use **UI Dark / Light** in the top right to switch themes. The language button shows the current language, **EN** or **中文**.
- Click empty space in the roll, the ruler or the waveform to seek. Clicking a note selects and auditions it at the current playhead position. Dragging notes or a selection preserves the playhead position. In the Cubase or Nuendo ARA editor the project and score playheads follow each other. A standalone window can also follow a running project that has the same score. If more than one project matches, seek in the intended ARA editor.
- Resize the ARA view with the host frame. Auto-maximize is in the toolbar. Use the close button in the host title bar to close the floating editor. Closing this editor leaves the project open. Turn it off to restore the floating window and drag its title bar. Follow and Auto-maximize start off. Tracks in the same ARA document share both options, which are saved with the project.
- Click, draw or change a note’s pitch to audition the guide piano. Its level follows the guide piano knob. ARA uses the host preview output when available and the system output if the host suspends audio processing. Select one note to see its MIDI velocity (1–127). Ctrl+Shift-drag notes vertically to adjust velocity. A selection changes by a common offset. Drag empty space with those modifiers to pan.
- Analyse audio prepares Auto, Polyphonic, Bass and Piano results for B. Click a mode below the roll to display it. Auto may match one of the specialist results. Edits stay with each mode. Generating a Prism A reference prepares General, Distorted guitar and Acoustic piano using the installed Prism. Enable PITCH to see the active mode’s own pitch map. Existing scores with saved guitar or piano pitch data can display it immediately. Drag the sensitivity dial and release to update every mode of the current take. Higher values apply stricter filtering. Shift-drag for 0.1% adjustments. Alt-click resets to 60%. Keep the neighbouring Profile-*.qqtake and *.qqpitch files with a moved score to switch offline. An older score prepares the group on first use.
- Choose grids and tracks from their dropdown lists. Click other choices to advance or Shift-click to go back. A lit switch is on. During playback or while stopped, hover for about half a second over a button, a monitor level or a note for help. Hover over empty space in the roll to see its shortcuts.
- The top row shows progress while QQ Daddy reads the audio, recognises notes and writes the score. If original Prism is installed, use Generate Prism A on an independent score with its source recording. Click A/B to switch. The original runs in a separate process.
- Scroll to pan time, Ctrl-scroll to zoom time at the pointer, Shift-scroll to scroll pitches, and Ctrl-Shift-scroll to zoom pitch. Click Overview or press F to fit the score. Drag the range in Overview to pan, or its edges to zoom. Range shows the detailed waveform. Light up Follow to page with the project cursor. The ruler offers straight, triplet and dotted grids. Q snaps selected starts and preserves duration. W snaps both ends and fills at least one cell. Both use the selected musical grid. Exactly halfway (50%) snaps to the earlier grid line. Beyond halfway snaps to the later one. E and the context menu command **Trim overlap to next note start** trim only the overlapping tail of the earlier selected note to the actual start of the next selected note of the same pitch. If the next note starts 17 ms behind the grid, the cut keeps that 17 ms offset. Both onsets and their velocities are preserved. Equal onsets are retained. The entire edit can be undone once. Note edges snap while dragging. Hold Shift or Ctrl to trim freely.
- Drag notes or their edges to snap to the current grid. Hold Ctrl or Shift for free movement. The grabbed note anchors a group move. The knob beside PITCH adjusts pitch-layer brightness (0–300%). Alt-click restores 100%. Alt-click or Alt-drag draws a note. Double-click empty space to add a note. New notes snap to the nearest grid line and start one cell long. Right-click a single note to split at the pointer, or selected notes of the same pitch to merge. The menu also offers Q, W and E. Up/Down transposes the selection by a semitone, and Shift+Up/Down by an octave. Ctrl+D (Cmd+D on Mac) repeats the selection from its end, preserving the rhythm and velocities and selecting the copies. Shift-click changes selection. Delete removes notes. Ctrl+Z undoes and Ctrl+Shift+Z redoes.
- Drag a box on empty space. **Compare** outlines the original notes in the range. **Restore** replaces the notes in the range with their originals, including deleted notes. A note is selected when its pitch and duration overlap the box, including notes that started earlier. Release to hide the box and keep the notes highlighted. Escape clears the selection. With no box, both actions apply to the full score. Restore is undoable.
- **Monitor mix** provides separate switches and levels for the recording and the QQ guide piano. Shift-drag a knob for fine adjustment. Alt-click or double-click it to return to 0 dB. QQ Daddy synthesizes its own guide piano locally from the edited MIDI. Space starts or stops playback.
- Drag **Drag MIDI** to a DAW track or folder, or choose **Save MIDI**. The file includes the current revision, note velocities and durations, tempo and meter. Place it at project zero with a matching tempo map for absolute timing.
- The Windows installer lets you choose the application folder. The default folder for opening scores and new transcriptions is Scores under that folder. You can choose another location. The standalone remembers its last folder and window size. Each score remembers its viewport.

## Transcribe against the project timeline

The standalone editor estimates the beat grid from the recording. For the host’s exact musical positions, align the audio in the DAW and use the ARA editor. The transcribe API also accepts a saved CPR, NPR or conductor MIDI as its tempo source.

If the event plays only part of the original WAV, the agent can specify its placement in the project, the offset into the WAV and the audible source duration. Keep the default timing to retain performance onsets, or choose a subdivision and a maximum shift in milliseconds. Review pitches and lengths, reconnect split notes and audition them against the recording.

| File | Purpose |
| --- | --- |
| `Review.qqscore` | Editable original and revised notes with beat anchors and display data. Saved scores reopen offline. Keep adjacent `.qqpitch` files with long scores. |
| `Original.mid` / `Edited.mid` | Original and revised notes on the source recording's local timeline. |
| `Project.mid` | Written when a project conductor is supplied. Import at project zero to retain project tempo, meter changes, placement and event trimming. |
| `QQ Review.cpr` / `QQ Review.npr` | Reference the source WAV in place and store the MIDI, QQ Daddy ARA and QQ score snapshot. For a linearly stretched event, export `Project.mid` to the existing project. |

Fresh transcription works on machines without the original Prism installation. Compare, Restore, Undo and Redo let you review and revise the recognized notes.

## Agent access

Pass a UTF-8 JSON request to `QQ Daddy CLI.exe --project-api request.json`. Use `score.read` for notes and the current revision. For `score.edit`, supply that revision and the note indices from the same read. If another editor saved first, read the score again. An optional destination creates a new score. Use `score.export` to create a new .mid, .cpr or .npr from the current revision.

```json
{"op":"score.read","source":"D:/Music/Review.qqscore","offset":0,"limit":32}
```

```json
{"op":"score.edit","source":"D:/Music/Review.qqscore","revision":"replace-with-current-revision","changes":[{"op":"update","index":0,"pitch_midi":40,"volume":0.63}]}
```

```json
{"op":"score.export","source":"D:/Music/Review.qqscore","revision":"replace-with-current-revision","destination":"D:/Music/Revised.mid"}
```

For existing DAW projects, use `summary`, `query`, `gaps` and `apply` for supported project parameters. Check `gaps` for each project.

Use `set_tempo_map` to write a complete step-tempo map, time signature map, or both to a new copy of a saved CPR or NPR. You can start from one tempo event and one signature. Send the source SHA-256 returned by `summary`. Each supplied array starts at tick zero and uses 480 ticks per quarter note. Signature changes fall on bar lines. Musical tracks retain their beat positions and linear tracks retain their absolute times. An ordered retime with the same number of points preserves their individual properties. When the count changes, points match by tick. Supply a moved point’s old tick as `source_tick` when also inserting or deleting points. Use `source_tick: null` for an explicitly new point.

Use `create_project` to create a new CPR or NPR offline. Set `destination` to a new project file. Audio tracks reference WAV files in `events`. MIDI `notes` specify pitch, velocity, start and duration, with both times in seconds. Instrument tracks take `type: "instrument"`, a `template_project` and the unique `template_track` name to carry over its instrument and static state. Playback requires that instrument to be installed.

## Windows installation

Save your work and close the DAW and transfer application. Put all installer files in the same folder and run a single `QQ-Daddy-1.4.37-Windows-x64-Setup.exe`. For split installers, leave every adjacent `.bin` file in that folder so Setup can read it. Setup starts in Simplified Chinese. Select **English** on its first screen for the English wizard. The application defaults to `D:\Program Files\QQ Daddy`. You can change the directory in Setup. Setup creates a QQ Daddy desktop shortcut and installs the ARA plug-in in the system VST3 folder. After checking the new runtime, it retires recognized ACE-DAW installations. Existing projects, media, preferences and backups stay in place.


## Monitor the score through a Cubase instrument

Enable **MIDI Out** at the bottom of the QQ Daddy extension. During playback, it sends the notes, velocities and durations of the active A or B score on MIDI channel 1. If the extension appears in the receiving track’s MIDI inputs, select it directly. Alternatively, add **QQ Daddy** as an audio insert on the source channel, click **Connect current score**, then choose that insert as the receiving track’s MIDI input. The insert passes audio through. Enable Monitor on the instrument track. For a MIDI track, route its output to an instrument. Use one input per destination. Stop, seek and loop release held notes. Seeking inside a held note chases it. Re-enable MIDI Out after reopening the project. The insert remembers the paired project.

## Listening to a Cubase channel from an agent

Place a regular **QQ Daddy** instance in the **last post-fader insert** on each instrument, audio or group channel you want to make available. When using QQ Host, place **QQ Host Bridge** there and QQ Daddy last in its main rack. Listening works independently of ARA and the desktop app.

This position includes the preceding effects and the channel fader. For the final pan, listen on a downstream stereo group or output that receives the panned signal. Separate FX returns enter the capture wherever their audio joins the signal. The panel shows the host track name and a short instance ID. Double-click the source name to label similar tracks or nested racks.

Start the local stdio MCP server with `QQ Daddy CLI.exe --live-audio mcp`. Call `list_audio_taps` to find a source by host, track name and instance ID. During playback or live performance, call `listen_audio` with its full `source` ID and `seconds` (0.05 to 4). Each host process handles one request at a time and returns the next mono or stereo audio window. Idle inserts accumulate no audio. Captured audio remains in memory. List the sources again after a host restart, and start playback if the host is suspending the channel.

To record the score MIDI in Cubase, record-enable the receiving instrument track. If Record immediately drops back to Play, check Transport → Punch Points → Activate Punch Out. To retain automatic punch out, select the audio event, press P to set the locators, then select the receiving instrument track and record.

In Stem separation, hover over the type, model or outputs for the intended use, input, delivery stems and listening tips. Film, reverb, noise, crowd, breaths, male/female vocals and stereo similarity are available. For a missing model, select Download model to review its size and destination.
