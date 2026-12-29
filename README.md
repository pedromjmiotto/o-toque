# O Toque: teaser 3D

- Roteiro: `docs/roteiro_o_toque_v2.md`
- Plano e andamento: `docs/PLANO.md`
- Controle de polígonos: `docs/asset_registry.csv`
- Controle de animações: `docs/anim_registry.csv`

## Como rodar (Windows, no PowerShell, a partir desta pasta)

Instale o Blender (blender.org). Depois:

```powershell
# gera a clareira, exporta os FBX, atualiza o registro e salva o .blend
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scenes/blockout_clearing.py

# valida antes de levar para a Unreal
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background blender/source/L_Clearing_Blockout.blend --python tools/validate_assets.py

# previas de cada plano (Cycles na CPU; demora alguns minutos)
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python tools/render_previews.py -- blender/source/L_Clearing_Blockout.blend
```

(Ajuste o caminho do Blender para a versão instalada.)

Na Unreal: abra `unreal/OToque/OToque.uproject` e rode `unreal/OToque/Python/otq_build_clearing.py` em *Tools > Execute Python Script*. Ele importa os FBX, monta `L_Clearing_Blockout`, cria o `MPC_Transform` e a sequência `LS_Teaser_Main` com os 17 planos. Pode rodar de novo: ele refaz tudo (o mapa e a sequência não vão para o git). A conversão de eixos tem autoteste: `python unreal/OToque/Python/otq_convert.py`.

Para ver o animatic: abra `blender/source/L_Clearing_Blockout.blend` e aperte Play. A câmera troca sozinha nos marcadores de cada plano.

## Mocap pelo celular: o que você precisa

Só o celular. Nenhum equipamento especial. Os apps de captura por vídeo, como Rokoko Vision, DeepMotion, QuickMagic e Move One, recebem um vídeo comum e devolvem a animação em FBX. Os preços e os planos gratuitos mudam, então confira na hora.

Para a gravação ficar boa:
1. **Celular parado.** Use um tripé ou apoie numa estante, na altura da cintura, de 3 a 4 m de distância.
2. **Corpo inteiro no quadro** o tempo todo, da cabeça aos pés.
3. **Boa luz e fundo liso.** Roupa justa e de cor diferente da parede. Nada de capa nem casaco largo.
4. **Comece e termine parado**, de braços abertos (pose em "T") por 2 segundos.
5. **Grave em 30 ou 60 fps**, várias tomadas de cada gesto.

Gestos que precisamos: tirar a luva da mão direita (cena 4), puxar a mão presa com o corpo inteiro (cena 10) e, se quiser, sentar ofegante olhando a palma (cena 13).

**Limite:** os dedos saem com pouca precisão nesses apps. O corpo e o braço vêm do mocap, e os dedos eu animo à mão.
