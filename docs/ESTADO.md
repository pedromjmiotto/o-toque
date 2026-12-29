# O Toque: estado do projeto (para continuar em outra sessão)

Leia este arquivo primeiro. Ele resume decisões, pendências e próximos passos.

## Onde está cada coisa
- `docs/roteiro_o_toque_v2.md`: roteiro atual (cerca de 57 s, 17 planos). O v1 está em `docs/roteiro_o_toque.md`, só como referência.
- `docs/PLANO.md`: plano de produção, decisões técnicas e andamento.
- `docs/asset_registry.csv`: assets, método, orçamento e contagem real de polígonos.
- `docs/anim_registry.csv`: animações, fonte e refino.
- `docs/TUTORIAL_PC.md`: passo a passo para o PC Windows (feito para a mãe do autor).
- `blender/lib/otq.py`: funções comuns do Blender.
- `blender/scenes/blockout_clearing.py`: gera a clareira inteira, as câmeras e o animatic.
- `blender/export/blockout/`: FBX dos placeholders e `layout_clearing.json` (posições para a Unreal).
- `blender/source/L_Clearing_Blockout.blend`: cena salva.
- `tools/validate_assets.py`, `tools/render_previews.py`, `tools/contact_sheet.py`: validação e prévias.
- `render/previews/`: um quadro por plano.
- `unreal/OToque/`: ainda vazio. O projeto da Unreal será criado no PC.

## Decisões já tomadas
- Motor: Unreal Engine 5. Modelagem procedural em Blender por script.
- Escala: 1 unidade = 1 metro. Nomes no formato `Categoria_Nome_NN`, em inglês.
- Animações: bibliotecas liberadas (Mixamo, Game Animation Sample, Fab). Cada uma é refinada no retarget (IK, correção de pés e mãos, camada aditiva).
- Personagem: MetaHuman liberado para corpo e rosto. Capa e roupa são do projeto.
- Mocap: só celular, com app de captura por vídeo (Rokoko Vision, DeepMotion ou Move One). Gestos: tirar a luva (cena 4), puxar a mão presa (cena 10) e, opcional, sentar olhando a palma (cena 13).
- Duração: fica como está (cerca de 57 s). Sem corte.
- Máquina do autor: Windows 11, placa de vídeo recente.
- Áudio: para depois.
- Criatura: aparece só em reflexos. Validado no Cycles; falta validar no Lumen na Unreal. Precisa de névoa iluminada atrás para virar silhueta.
- Repositório público: `pedromjmiotto/o-toque`. O autor escolheu público; sugerimos privado, mas a decisão é dele.

## Pendências
1. **Vozes (40?):** o roteiro é sem diálogo. Falta definir o que as vozes fazem (sussurros, respiração, outra coisa), quantas são e quantas falas cada uma tem. Só então escrever o passo a passo do Google AI Studio. Não usar voz real sem autorização. Conferir os termos de uso do Google sobre áudio comercial.
2. **Conexão com o PC:** o autor não vai ao computador. Quem faz a parte do PC é a mãe, com `TUTORIAL_PC.md`.
3. **Projeto da Unreal:** escrever o script de importação (lê `layout_clearing.json`), o `MPC_Transform`, a Level Sequence com os 17 planos e o teste da criatura no reflexo.
4. **Materiais e efeitos:** cristal (duas instâncias da mesma árvore), chão que vira espelho, membrana na pedra, ondulação da mochila, onda de luz, folhas com Niagara.
5. **Personagem:** MetaHuman criado no PC, retarget das animações e refino.
6. **Névoa iluminada** atrás da criatura, para ela aparecer como silhueta.
7. **Render final:** Movie Render Queue, 24 fps, 2.39:1.

## Próximo passo sugerido
Confirmar com o autor o uso das vozes. Depois, escrever o projeto da Unreal (pendência 3), porque ele desbloqueia todo o resto.
