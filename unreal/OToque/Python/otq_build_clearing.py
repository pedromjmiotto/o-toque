"""Monta o animatic da clareira na Unreal a partir do blockout do Blender.

Le:
- blender/export/blockout/*.fbx              malhas
- blender/export/blockout/layout_clearing.json   posicoes
- blender/export/blockout/animatic_clearing.json planos, cameras e objetos animados

Cria (e recria ao rodar de novo):
- /Game/OToque/<Pasta>/Blockout/<Asset>        malhas importadas
- /Game/OToque/Materials/MPC_Transform          TransformProgress, PulsePhase, MembraneStretch, VeinFlow
- /Game/OToque/Maps/L_Clearing_Blockout         mapa com a cena, lua e nevoa volumetrica
- /Game/OToque/Sequences/LS_Teaser_Main         17 marcadores, cortes de camera, animacao e TransformProgress

Rodar na Unreal: Tools > Execute Python Script > este arquivo.
"""

import json
import sys
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parents[1]
sys.path.insert(0, str(ROOT / "unreal" / "OToque" / "Python"))
import otq_convert as cv  # noqa: E402

BLOCKOUT = ROOT / "blender" / "export" / "blockout"
MAP = "/Game/OToque/Maps/L_Clearing_Blockout"
SEQ_DIR, SEQ_NAME = "/Game/OToque/Sequences", "LS_Teaser_Main"
MPC_DIR, MPC_NAME = "/Game/OToque/Materials", "MPC_Transform"
MPC_PARAMS = ["TransformProgress", "PulsePhase", "MembraneStretch", "VeinFlow"]
# PLANO.md secao 1: 0 ate 0:20, sobe a 1 ate 0:27, fica em 1 ate 0:39, desce a 0 ate 0:42
TRANSFORM_KEYS_S = [(0, 0.0), (20, 0.0), (27, 1.0), (39, 1.0), (42, 0.0)]
FOLDER = {"Tree": "Environment", "Rock": "Environment", "Root": "Environment", "Ground": "Environment",
          "Leaf": "Environment", "Prop": "Props", "Char": "Characters", "Creature": "Creature"}
TAG = "OTQ_Blockout"
# Lua: mesma rotacao do Light_Moon_01 do blockout_clearing.py (Euler XYZ, graus)
MOON_EULER = (55.0, 0.0, 30.0)
EXPOSURE_BIAS = 3.5

assets = unreal.AssetToolsHelpers.get_asset_tools()
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
warnings = []


def rotator(rpy):
    return unreal.Rotator(roll=rpy[0], pitch=rpy[1], yaw=rpy[2])


def vector(v):
    return unreal.Vector(*v)


# ------------------------------------------------------------------ malhas
def import_meshes():
    meshes = {}
    for fbx in sorted(BLOCKOUT.glob("*.fbx")):
        name = fbx.stem
        dest = f"/Game/OToque/{FOLDER[name.split('_')[0]]}/Blockout"
        opts = unreal.FbxImportUI()
        opts.set_editor_property("import_mesh", True)
        opts.set_editor_property("import_as_skeletal", False)
        opts.set_editor_property("import_animations", False)
        opts.set_editor_property("import_materials", True)
        opts.set_editor_property("import_textures", False)
        opts.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
        sm = opts.static_mesh_import_data
        sm.set_editor_property("combine_meshes", True)
        sm.set_editor_property("convert_scene", True)
        sm.set_editor_property("force_front_x_axis", False)   # a conversao de eixos em otq_convert supoe isso
        sm.set_editor_property("import_uniform_scale", 1.0)
        # reimportar por cima perde materiais novos (a malha sai xadrez): apaga antes
        if unreal.EditorAssetLibrary.does_asset_exist(f"{dest}/{name}"):
            unreal.EditorAssetLibrary.delete_asset(f"{dest}/{name}")
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", str(fbx))
        task.set_editor_property("destination_path", dest)
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("save", True)
        task.set_editor_property("options", opts)
        assets.import_asset_tasks([task])
        mesh = unreal.load_asset(f"{dest}/{name}")
        if mesh is None:
            raise RuntimeError(f"Falhou a importacao de {fbx.name}")
        meshes[name] = mesh
    if not meshes:
        raise RuntimeError(f"Nenhum FBX em {BLOCKOUT}. Rode antes o blockout_clearing.py no Blender.")
    return meshes


# ------------------------------------------------------------------ MPC
def make_mpc():
    path = f"{MPC_DIR}/{MPC_NAME}"
    mpc = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if mpc is None:
        mpc = assets.create_asset(MPC_NAME, MPC_DIR, unreal.MaterialParameterCollection,
                                  unreal.MaterialParameterCollectionFactoryNew())
    params = list(mpc.get_editor_property("scalar_parameters"))
    have = {str(p.get_editor_property("parameter_name")) for p in params}
    for name in MPC_PARAMS:   # so acrescenta: trocar os existentes quebraria materiais que ja os usam
        if name not in have:
            p = unreal.CollectionScalarParameter()
            p.set_editor_property("parameter_name", name)
            p.set_editor_property("default_value", 0.0)
            params.append(p)
    mpc.set_editor_property("scalar_parameters", params)
    unreal.EditorAssetLibrary.save_asset(path)
    return mpc


# ------------------------------------------------------------------ mapa
def open_map():
    if unreal.EditorAssetLibrary.does_asset_exist(MAP):
        level_sub.load_level(MAP)
        for a in actors_sub.get_all_level_actors():
            if a.actor_has_tag(TAG):
                actors_sub.destroy_actor(a)
    else:
        level_sub.new_level(MAP)


def tag(actor, label, folder):
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.set_editor_property("tags", list(actor.get_editor_property("tags")) + [TAG])
    return actor


def place_layout(meshes, animated):
    layout = json.loads((BLOCKOUT / "layout_clearing.json").read_text(encoding="utf-8"))
    by_name = {}
    with unreal.ScopedSlowTask(len(layout), "Montando a clareira") as task:
        task.make_dialog(True)
        for item in layout:
            task.enter_progress_frame(1)
            a = actors_sub.spawn_actor_from_object(meshes[item["asset"]], vector(cv.loc(item["location_m"])),
                                                   rotator(cv.euler(item["rotation_deg"])))
            a.set_actor_scale3d(vector(item["scale"]))
            tag(a, item["object"], f"Blockout/{item['collection']}")
            comp = a.static_mesh_component
            if item["object"] in animated:
                comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            if item["collection"] == "ReflectionOnly":   # PLANO 3.2, opcao A: so aparece em reflexos
                comp.set_render_in_main_pass(False)
                comp.set_editor_property("render_in_depth_pass", False)   # senao deixa um recorte preto na imagem
                comp.set_cast_shadow(False)
            by_name[item["object"]] = a
    return by_name


def add_lights():
    c0, c1, c2 = cv.blender_matrix(MOON_EULER)   # luz do Blender aponta para -Z local
    moon = actors_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000),
                                             rotator(cv.rot_from_xz(cv.vec([-v for v in c2]), cv.vec(c1))))
    tag(moon, "Light_Moon_01", "Blockout/Lights")
    lc = moon.get_editor_property("light_component")
    lc.set_intensity(1.0)
    lc.set_light_color(unreal.LinearColor(0.6, 0.7, 1.0, 1.0))
    fog = actors_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    tag(fog, "FX_Fog_01", "Blockout/Lights")
    fc = fog.get_editor_property("component")
    fc.set_volumetric_fog(True)   # a criatura precisa de nevoa iluminada atras
    fc.set_fog_density(0.002)     # o padrao (0.02) cobre a clareira inteira
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.004, 0.006, 0.014, 1.0))   # ceu do Blender
    sky = actors_sub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
    tag(sky, "Light_Sky_01", "Blockout/Lights")
    # exposicao fixa: com a automatica a cena de noite sai preta ou cinza
    ppv = actors_sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    tag(ppv, "FX_Exposure_01", "Blockout/Lights")
    ppv.set_editor_property("unbound", True)
    pp = ppv.get_editor_property("settings")
    for key, value in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                       ("auto_exposure_apply_physical_camera_exposure", False),
                       ("auto_exposure_bias", EXPOSURE_BIAS)):
        pp.set_editor_property("override_" + key, True)
        pp.set_editor_property(key, value)
    ppv.set_editor_property("settings", pp)


def spawn_cameras(anim):
    cams = {}
    for c in anim["cameras"]:
        k = c["keys"][0]
        a = actors_sub.spawn_actor_from_class(unreal.CineCameraActor, vector(cv.loc(k["location_m"])),
                                              rotator(cv.rot_from_xz(cv.vec(k["forward"]), cv.vec(k["up"]))))
        tag(a, c["name"], "Blockout/Cameras")
        comp = a.get_cine_camera_component()
        fb = comp.get_editor_property("filmback")
        fb.set_editor_property("sensor_width", c["sensor_mm"])
        fb.set_editor_property("sensor_height", c["sensor_mm"] / 2.39)   # 2.39:1, como o render do Blender
        comp.set_editor_property("filmback", fb)
        comp.set_editor_property("current_focal_length", c["lens_mm"])
        fs = comp.get_editor_property("focus_settings")
        fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)   # sem desfoque no animatic
        comp.set_editor_property("focus_settings", fs)
        cams[c["name"]] = (a, c)
    return cams


# ------------------------------------------------------------------ sequencia
def add_root_track(seq, cls):
    add = getattr(seq, "add_track", None) or seq.add_master_track   # add_master_track: UE antes da 5.2
    return add(cls)


def binding_id(seq, binding):
    if hasattr(seq, "get_portable_binding_id"):
        return seq.get_portable_binding_id(seq, binding)
    return seq.get_binding_id(binding)


def key_transform(seq, binding, keys, end_frame):
    """keys: [(frame, (x, y, z) cm, (roll, pitch, yaw))], amostradas a cada frame: interpolacao linear."""
    track = binding.add_track(unreal.MovieScene3DTransformTrack)
    section = track.add_section()
    section.set_range(0, end_frame)
    get = getattr(section, "get_all_channels", None)
    channels = list(get() if get else section.get_channels_by_type(unreal.MovieSceneScriptingDoubleChannel))
    rot = [cv.unwrap([k[2][i] for k in keys]) for i in range(3)]
    lin = unreal.MovieSceneKeyInterpolation.LINEAR
    for n, (frame, loc, _) in enumerate(keys):
        values = list(loc) + [rot[0][n], rot[1][n], rot[2][n]]
        for ch, v in zip(channels[:6], values):   # ordem: Location XYZ, Rotation X(roll) Y(pitch) Z(yaw)
            ch.add_key(unreal.FrameNumber(frame), v, interpolation=lin)


def build_sequence(anim, cams, by_name, mpc):
    path = f"{SEQ_DIR}/{SEQ_NAME}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    seq = assets.create_asset(SEQ_NAME, SEQ_DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    fps, end = anim["fps"], anim["end_frame"]
    seq.set_display_rate(unreal.FrameRate(fps, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(end)
    tr = seq.get_tick_resolution()
    tick = lambda f: cv.to_tick(f, (fps, 1), (tr.numerator, tr.denominator))

    for s in anim["shots"]:   # marcadores dos 17 planos (em ticks, nao em frames)
        mark = unreal.MovieSceneMarkedFrame()
        mark.set_editor_property("frame_number", unreal.FrameNumber(tick(s["start_frame"])))
        mark.set_editor_property("label", s["name"])
        seq.add_marked_frame(mark)

    cam_bindings = {}
    for name, (actor, c) in cams.items():
        b = seq.add_possessable(actor)
        cam_bindings[name] = b
        if len(c["keys"]) > 1:
            key_transform(seq, b, [(k["frame"], cv.loc(k["location_m"]),
                                    cv.rot_from_xz(cv.vec(k["forward"]), cv.vec(k["up"]))) for k in c["keys"]], end)

    cut = add_root_track(seq, unreal.MovieSceneCameraCutTrack)
    for s in anim["shots"]:
        if s["camera"] is None:   # S16 titulo e S17 pos-titulo: ainda sem camera
            continue
        sec = cut.add_section()
        sec.set_range(s["start_frame"], s["end_frame"])
        sec.set_camera_binding_id(binding_id(seq, cam_bindings[s["camera"]]))

    for o in anim["objects"]:
        b = seq.add_possessable(by_name[o["object"]])
        key_transform(seq, b, [(k["frame"], cv.loc(k["location_m"]), cv.euler(k["rotation_deg"])) for k in o["keys"]], end)

    try:
        mt = add_root_track(seq, unreal.MovieSceneMaterialParameterCollectionTrack)
        mt.set_editor_property("mpc", mpc)
        sec = mt.add_section()
        sec.set_range(0, end)
        for t, v in TRANSFORM_KEYS_S:
            sec.add_scalar_parameter_key("TransformProgress", unreal.FrameNumber(tick(t * fps)), v)
    except Exception as e:  # o resto da sequencia continua util sem esta trilha
        warnings.append(f"Trilha do MPC_Transform nao foi criada ({e}). Adicione a mao: + Track > Material Parameter Collection.")

    unreal.EditorAssetLibrary.save_asset(path)
    return seq


# ------------------------------------------------------------------ main
def main():
    anim_path = BLOCKOUT / "animatic_clearing.json"
    if not anim_path.exists():
        raise RuntimeError(f"Falta {anim_path}. Rode antes o blockout_clearing.py no Blender.")
    anim = json.loads(anim_path.read_text(encoding="utf-8"))
    meshes = import_meshes()
    mpc = make_mpc()
    open_map()
    by_name = place_layout(meshes, {o["object"] for o in anim["objects"]})
    add_lights()
    cams = spawn_cameras(anim)
    build_sequence(anim, cams, by_name, mpc)
    level_sub.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    for w in warnings:
        unreal.log_warning("AVISO: " + w)
    unreal.log(f"OK: {len(meshes)} malhas, {len(by_name)} objetos, {len(cams)} cameras, "
               f"{len(anim['shots'])} planos em {SEQ_DIR}/{SEQ_NAME}" + (f", {len(warnings)} aviso(s)" if warnings else ""))


main()
