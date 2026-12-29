"""Cria o MetaHuman do viajante (/Game/OToque/Characters/MetaHuman/MH_Traveler).

Parte de um modelo pronto da Epic, pede o esqueleto do rosto e as texturas de pele.
Precisa do componente "MetaHuman Creator Core Data" e de login Epic ja feito no editor
(na primeira vez, abra o personagem e use o rig automatico: o login abre no navegador).
Se o personagem ja existe, nao faz nada (apague o asset para refazer).
"""

import unreal

PRESET = "Cameron"
PATH = "/Game/OToque/Characters/MetaHuman/MH_Traveler"


def main():
    if unreal.EditorAssetLibrary.does_asset_exist(PATH):
        unreal.log(f"OK: {PATH} ja existe")
        return
    unreal.EditorAssetLibrary.duplicate_asset(f"/MetaHumanCharacter/Optional/Presets/{PRESET}", PATH)
    char = unreal.load_asset(PATH)
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if not sub.try_add_object_to_edit(char):
        raise RuntimeError("Personagem ja aberto para edicao")
    try:
        rig = unreal.MetaHumanCharacterAutoRiggingRequestParams()
        rig.blocking, rig.report_progress = True, False
        rig.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        sub.request_auto_rigging(char, rig)
        tex = unreal.MetaHumanCharacterTextureRequestParams()
        tex.blocking, tex.report_progress = True, False
        sub.request_texture_sources(char, tex)
        if not sub.can_build_meta_human(char):
            raise RuntimeError("Rig ou texturas nao vieram: confira o login Epic no log")
        unreal.EditorAssetLibrary.save_asset(PATH, only_if_is_dirty=False)
        unreal.log(f"OK: {PATH} criado com rosto e pele")
    finally:
        sub.remove_object_to_edit(char)


main()
