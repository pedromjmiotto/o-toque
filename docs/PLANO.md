# O Toque - Plano de produção (v2)

Status: **aprovado. Etapa 1 (estrutura e blockout) concluída.** Ver a seção 9.
Roteiro de referência: `roteiro_o_toque_v2.md` (cerca de 57 s, contando o título e a cena pós-título).

---

## 0. Regras do projeto (atualizadas)

- Unidades: 1 unidade = 1 metro.
- Nomes em inglês, sem espaços, no formato `Categoria_Nome_Variante`.
- **Modelos 3D:** todos criados neste projeto. Nada de modelos de bibliotecas.
- **Animações: bibliotecas liberadas.** Para cada ação, escolho a melhor animação disponível, faço o retarget para o personagem e a refino (seção 4). A licença de cada animação fica registrada em `docs/anim_registry.csv`.
- Todo asset tem a contagem de polígonos registrada em `docs/asset_registry.csv`.
- Áudio: fica para depois. O roteiro só marca a intenção de cada som.
- **MetaHuman liberado** para o viajante (corpo e rosto). A roupa e a capa são nossas.
- **Duração:** fica como está no roteiro v2 (cerca de 57 s).

---

## 1. Planos e durações

| # | Tempo | Dur. | Plano | Câmera |
|---|-------|------|-------|--------|
| 1 | 0:00-0:05 | 5 s | Copa | Descida vertical lenta (crane) |
| 2 | 0:05-0:09 | 4 s | Os veios | Rente ao chão, acompanha a bota |
| 3 | 0:09-0:13 | 4 s | A clareira | Aberto, fixo, por trás |
| 4 | 0:13-0:16 | 3 s | A luva | Close lateral |
| 5 | 0:16-0:19 | 3 s | A pedra responde | Por cima do ombro, depois close na pedra |
| 6 | 0:19-0:21 | 2 s | Contato | Close extremo |
| 7 | 0:21-0:28 | 7 s | Transformação | Órbita de 360°, sem corte |
| 8 | 0:28-0:32 | 4 s | A outra mão | Inclinação para o espelho |
| 9 | 0:32-0:35 | 3 s | Ele sente | Close nos dedos, close nos olhos, ponto de vista dele |
| 10 | 0:35-0:37 | 2 s | Preso | Médio, câmera na mão |
| 11 | 0:37-0:39 | 2 s | Queda | Médio, com tremor |
| 12 | 0:39-0:42 | 3 s | O mundo volta | Aberto |
| 13 | 0:42-0:45 | 3 s | A marca | Close na palma |
| 14 | 0:45-0:48 | 3 s | O caminho | Ponto de vista dele, longa distância focal |
| 15 | 0:48-0:51 | 3 s | A escolha | Aberto por trás, com a poça em primeiro plano |
| 16 | 0:51-0:55 | 4 s | Título | Gráfico |
| 17 | 0:55-0:57 | 2 s | Cena pós-título | Fixo |

**Parâmetros globais** (`MPC_Transform`, animados no Sequencer):
- `TransformProgress`: `0` até 0:20, sobe a `1` entre 0:20 e 0:27, fica em `1` até 0:38, desce a `0` entre 0:39 e 0:42.
- `PulsePhase`: o pulso da marca e das pedras distantes (0:42 a 0:48).
- `MembraneStretch`: a membrana da cena 10.
- `VeinFlow`: os veios das raízes e da pedra (cenas 2 e 5).

---

## 2. Assets

**Métodos:** BL-script = modelado por script no Blender, feito pelo Claude. UE-fx = material, Niagara, luz ou física na Unreal. Humano = escultura ou acabamento manual.

| Asset | Método | Notas |
|-------|--------|-------|
| `Char_Traveler_01` | **MetaHuman** + roupa própria | Resolve rosto, olhos e mãos dos closes (cenas 4, 6, 9 e 13). O esqueleto do MetaHuman é compatível com o retarget de bibliotecas. O proxy do blockout é só um marcador. |
| `Char_Traveler_Cape_01` | BL-script + UE-fx | Simulação de tecido com Chaos Cloth. |
| `Prop_Glove_01` | BL-script | Luva de couro. Precisa de uma deformação que acompanhe a mão ao ser tirada. |
| `Prop_Backpack_01` | BL-script + UE-fx | Física de queda. |
| `Rock_Glow_01` | BL-script + UE-fx | Veios em máscara. `VeinFlow` move os veios na direção da mão (cena 5). |
| `Rock_Glow_02` a `_05` | BL-script (variantes) | As pedras do caminho. São distantes, então têm poucos polígonos. |
| `Tree_Oak_01` a `_04` | BL-script | O cristal é feito por material, com duas instâncias da mesma malha (seção 3). |
| `Root_Moss_01` a `_03` | BL-script + UE-fx | Raízes com os veios pulsantes (cena 2). Uma delas é a raiz do tropeço. |
| `Leaf_Oak_01` | BL-script + UE-fx | Niagara: queda lenta perto da pedra, congelamento, "chuva" na volta e cena pós-título. |
| `Ground_Forest_01` | BL-script + UE-fx | Material de terra que vira espelho. Ondulação de água no impacto da mochila (cena 11). |
| `Prop_Puddle_01` | BL-script + UE-fx | Poça com reflexo planar (cena 15). |
| `Creature_Silhouette_01` | BL-script | Corpo alto e fino, sem rosto. Aparece só em reflexos. |
| `Creature_Hand_01` | BL-script (base) + Humano (refino) | Aparece em close na cena 8. Dedos longos, sem unhas e pálidos. |
| `FX_HandPrint_01` | UE-fx | A marca com a forma da mão da criatura, na palma dele. |
| `FX_GlowWave_01`, `FX_Breath_01`, `FX_Fog` | UE-fx | Onda de luz, vapor da respiração e névoa volumétrica. |
| `UI_Title_01` | Humano (design) + UE | Logo com textura de veios. |

---

## 3. Decisões técnicas

1. **Madeira e cristal.** Duas instâncias da mesma malha: a madeira, opaca, some com *dither*, e o cristal, translúcido com refração, aparece pela mesma máscara radial.
2. **Criatura só no reflexo.** Será testado já no protótipo:
   - opção A: `Render In Main Pass = false` com reflexo por Lumen ou ray tracing;
   - opção B: Planar Reflection com a criatura num canal de visibilidade só dele.

   A poça da cena 15 usa a mesma técnica.
3. **Mão da criatura "por baixo" da pedra.** É uma cópia espelhada da pedra mais a mão, posicionada abaixo do chão e visível só no reflexo. Não precisa de truque de câmera.
4. **Membrana (cena 10).** World Position Offset no material da pedra e do chão, puxando os vértices na direção da mão, controlado por `MembraneStretch`. A pedra precisa de malha densa na área do toque.
5. **Ondulação da mochila.** Ondas concêntricas no material do chão, por *normal map* animado a partir do ponto de impacto.
6. **Automação.** Python do editor da Unreal para importar assets, criar materiais e montar a sequência. Sem C++ por enquanto.
7. **Saída.** Movie Render Queue, 24 fps, proporção 2.39:1 (cinema). Uma versão 16:9 é opcional.

---

## 4. Animação: fontes e refino

### Fontes (a verificar e baixar, com a licença registrada)

| Fonte | Custo | Uso |
|-------|-------|-----|
| **Game Animation Sample (Epic)** | Grátis | Centenas de animações de locomoção de alta qualidade, já no esqueleto do UE5. É a melhor base para caminhar e parar. |
| **Mixamo (Adobe)** | Grátis, precisa de conta Adobe | Biblioteca grande: tropeçar, cair, levantar, pegar objetos, alcançar algo. |
| **Fab (marketplace da Epic)** | Grátis e pago | Pacotes de mocap mais cinematográficos, se faltar alguma coisa. |
| **Mocap gravado por você com o celular** (por exemplo, apps de captura por vídeo) | Grátis ou barato | Para gestos que não existem prontos, como tirar a luva. |

**Observação:** daqui da nuvem eu não acesso o Mixamo nem a Fab, porque exigem login e esses sites não estão liberados na rede deste ambiente. Você baixa os arquivos e eu cuido do resto.

### Escolha por ação

| Ação (cena) | Fonte provável | Refino que eu faço |
|-------------|----------------|--------------------|
| Caminhar cauteloso, olhando para baixo (2) | Game Animation Sample | Cabeça e coluna inclinadas para o chão, passo mais curto, pés travados por IK no terreno |
| Parar na borda da clareira (3) | Game Animation Sample (paradas) | Respiração aditiva, ombros sobem |
| Tirar a luva (4) | Não existe pronta. Keyframe meu ou seu mocap | Animação de dedos à mão no Control Rig |
| Estender a mão e tocar (5, 6) | Mixamo (alcançar) | IK prendendo os dedos no ponto exato da pedra, desaceleração antes do contato |
| Olhar maravilhado em volta (7) | Idle com *look-around* | Sincronizar o olhar com o giro da câmera |
| Dedos se contraindo (9) | Keyframe | Curva rápida e involuntária |
| Puxar a mão presa (10) | Keyframe sobre uma pose de puxar | Mão travada por IK enquanto o corpo puxa, depois a soltura |
| Tropeçar e cair sentado (11) | Mixamo (tropeçar para trás e cair) | Ajustar o tempo para a raiz, o impacto no chão e a mochila escapando do ombro |
| Sentado, ofegante, olhando a palma (13) | Mixamo (sentado) mais keyframe no braço | Respiração exagerada que vai acalmando |
| Levantar e pegar a mochila (15) | Mixamo (levantar e pegar) | Emendar as duas sem corte, primeiro passo decidido |
| Criatura: inclinar a cabeça, deslizar os dedos, afundar | Keyframe meu | Movimento propositalmente "errado": lento, sem antecipação, articulações rígidas |

### Como vou "dar o toque final"
- **Retarget** com o IK Retargeter, para o esqueleto do viajante.
- **Correção de pés e mãos** com IK, para eliminar o deslize e garantir o contato real com a pedra e o chão.
- **Camada aditiva no Control Rig**: peso, antecipação, respiração e microtremores no frio.
- **Ajuste de tempo** (time warp) para cada ação cair no tempo da câmera.
- **Movimento secundário**: a capa e a mochila pela física, não pela animação.
- **Revisão visual**: renderizo quadros de teste e reviso cada ação quadro a quadro antes de aprovar.

---

## 5. Caminho para quem nunca usou Unreal

Você não precisa aprender Blueprints para este teaser. Eu escrevo os scripts, e o seu papel no editor é pequeno:

1. **Instalar:** o Epic Games Launcher, depois a Unreal Engine 5 (a versão mais recente estável) e o Blender.
2. **Abrir o projeto** que eu preparar (`unreal/OToque/OToque.uproject`).
3. **Rodar um script:** no menu *Tools > Execute Python Script*. É assim que cada etapa minha entra no projeto.
4. **Ver a sequência:** abrir `LS_Teaser_Main` e apertar Play no Sequencer.
5. **Renderizar:** em *Movie Render Queue*, com o preset que eu deixar pronto.

Opcional, se você quiser entender mais: o curso gratuito "Your First Hour in Unreal Engine" e a introdução ao Sequencer, na plataforma de aprendizado da Epic, em cerca de 2 horas no total.

**Requisito de máquina:** a Unreal 5 com Lumen precisa de uma placa de vídeo dedicada razoável. Me diga qual é a sua.

---

## 6. Perguntas resolvidas

- MetaHuman: liberado.
- Máquina: Windows 11, com placa de vídeo recente. Lumen e ray tracing ligados.
- Mocap: só o celular (ver o README).

## 7. Estrutura de pastas

```
OToque/
├── docs/          roteiros, PLANO.md, asset_registry.csv, anim_registry.csv
├── blender/
│   ├── lib/       escala, nomes, UV, export FBX, validação
│   ├── assets/    um script por asset
│   ├── scenes/    layout da clareira
│   ├── source/    .blend gerados
│   └── export/    .fbx
├── animation/
│   ├── source/    downloads de bibliotecas e mocap (originais, sem edição)
│   └── refined/   animações retargetadas e refinadas
├── unreal/OToque/
│   ├── Content/OToque/{Characters,Creature,Environment,Props,Materials,VFX,Animation,Sequences,Maps,UI}
│   └── Python/    scripts de automação
├── tools/         validate_assets.py
├── audio/         (depois)
└── render/
```

---

## 8. Ordem de execução (após aprovação)

1. Criar as pastas, os registros de assets e de animação, as funções comuns do Blender e o validador.
2. Blockout da clareira no Blender, em escala real: árvores, pedra, raízes, posição da poça e do personagem.
3. **Animatic:** protótipo com caixas cinzas na Unreal, com os 17 planos da Level Sequence e o `MPC_Transform` funcionando. Inclui o teste da criatura só no reflexo. **É aqui que validamos o ritmo do roteiro.**
4. Assets procedurais e materiais (cristal, espelho, membrana, ondulação).
5. Niagara: folhas, onda de luz, respiração.
6. Personagem e animações: download, retarget e refino.
7. Iluminação final e render.

---

## 9. Andamento

### Etapa 1: estrutura e blockout (concluída)
- `blender/lib/otq.py`: funções comuns (unidades, nomes, malhas com UV, materiais, câmeras, registro, export FBX e layout JSON).
- `blender/scenes/blockout_clearing.py`: a clareira inteira em escala real.
  - 20 assets, 417 objetos, 320 árvores e 15 câmeras.
  - Marcadores dos 17 planos.
  - Animatic: o viajante anda, cai e levanta; a mochila cai; o chão vira espelho; a criatura é visível só em reflexos.
- `tools/validate_assets.py`: 0 erros.
- `tools/render_previews.py` e `tools/contact_sheet.py`: prévias em `render/previews/`.
- Export: `blender/export/blockout/*.fbx` e `layout_clearing.json`.

### O que as prévias mostraram
- **Criatura só no reflexo: funciona.** Validado no Cycles; ainda falta validar no Lumen. Mas, contra a floresta escura, ela some. **Precisa de névoa iluminada atrás** para virar silhueta. Isso entra como requisito de iluminação dos planos 8, 9, 12 e 15.
- **Poça do plano 15:** para o reflexo mostrar a criatura de corpo inteiro, a câmera precisa ficar a cerca de 18 cm do chão, com a poça logo à frente da lente, entre 0,4 e 1,7 m. Isso é física de reflexo, não escolha estética.
- **Closes (planos 4, 6, 9 e 13):** o proxy não tem mãos nem rosto. Esses enquadramentos serão refeitos na Unreal com o MetaHuman.

### Etapa 2: projeto da Unreal (escrito, falta rodar no PC)
- `unreal/OToque/Python/otq_build_clearing.py` importa os FBX, monta `L_Clearing_Blockout` (com a lua, o céu e a névoa volumétrica), cria o `MPC_Transform` e a `LS_Teaser_Main`: 17 marcadores, cortes de câmera dos planos 1 a 15, o viajante, a mochila e a criatura animados, e `TransformProgress` com as chaves desta seção 1.
- O Blender agora também grava `animatic_clearing.json`.
- Conversão de eixos: (x, y, z) → (x, −y, z); rotação: roll = X, pitch = −Y, yaw = −Z. Tem autoteste em `otq_convert.py`.

### Próxima etapa (o que falta da Etapa 2)
Projeto da Unreal e animatic:
- script Python que importa os FBX e monta a cena a partir de `layout_clearing.json`;
- `MPC_Transform`;
- Level Sequence com os 17 planos;
- teste do reflexo só da criatura com Lumen.
