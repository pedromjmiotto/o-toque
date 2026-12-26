# O Toque - Roteiro, plano e prompts para o Claude Code

Este arquivo reúne tudo o que foi definido até agora: o roteiro revisado do teaser de 26 segundos, as notas de produção 3D, a escolha de engine e ferramentas, os skills sugeridos e um prompt inicial pronto para colar no Claude Code.

## Parte 1 - Conceito

- **Título de trabalho:** O Toque
- **Logline:** Um viajante encontra uma pedra brilhante no meio de uma floresta. Ao tocá-la, o mundo se transforma. Quando ele solta, tudo volta ao normal, mas algo o observa de volta.
- **Tom:** silêncio quase total, sons naturais, um tom grave sustentado que entra no toque e some no fim.
- **Formato:** teaser de 20 a 30 segundos, 3D, em tempo real (engine), sem diálogo.

## Parte 2 - Roteiro cena a cena (26 segundos + título)

### 0:00 - 0:04 | Abertura
- Plano aberto e lento de uma floresta à noite, névoa baixa, folhas caindo.
- A câmera desliza entre os troncos até revelar o viajante de costas, de capa, diante de uma pedra com veios azuis.
- Som: vento, grilos, um galho estalando ao longe.

### 0:04 - 0:07 | Aproximação
- Close na mão do viajante, em câmera baixa, indo em direção à pedra.
- A respiração dele aparece como vapor.
- Som: a respiração e um zumbido baixo que começa.

### 0:07 - 0:10 | O toque
- A mão encosta na pedra. Corte seco para o close dos dedos.
- Uma onda de luz sai da pedra e percorre o chão.
- Som: o zumbido vira um tom grave sustentado.

### 0:10 - 0:16 | A transformação
- A floresta muda a partir da mão, em uma onda: as árvores viram cristal translúcido, as folhas param no ar, o chão vira uma superfície espelhada, as cores passam para azul e dourado.
- A câmera gira em volta do viajante, sem corte, em um movimento lento.
- Som: o tom grave se abre em um coro sutil e as folhas param com um som de sino.

### 0:16 - 0:18 | O motivo do susto
- No reflexo do chão espelhado, aparece uma silhueta alta e fina atrás dele. Ela não está lá de verdade.
- Close nos olhos do viajante, que se arregalam.
- Som: o coro cai para um silêncio total por meio segundo.

### 0:18 - 0:20 | A reação
- Ele puxa a mão com força e se afasta, tropeçando em uma raiz.
- A mochila escapa do ombro e cai no chão, com um som seco.
- Ele cai sentado, com as costas no chão. A câmera acompanha com um leve tremor.

### 0:20 - 0:23 | A volta ao normal
- A transformação se desfaz a partir da mão, em sentido inverso: o cristal volta a madeira, as folhas caem, as cores retornam.
- A silhueta no reflexo desaparece junto com o cristal.
- Som: o tom grave cai até sumir. Sobra o vento.

### 0:23 - 0:26 | O gancho final
- Ele se levanta devagar, olha a palma da mão. Uma marca de luz fraca pulsa uma vez e apaga.
- Ele ergue a cabeça e vê, ao longe entre as árvores, uma segunda pedra brilhando, pulsando no mesmo ritmo que a marca na sua mão.
- Corte para a tela preta.

### 0:26 - 0:29 | Título
- Logo do jogo com a frase "Em breve".
- Som: a trilha volta com o tom grave por um segundo e some.

**Duração total:** 29 segundos (26 de cena + 3 de título).
**Versão de 20 segundos:** corte o bloco de 0:23 a 0:26 e mantenha só o título.

## Parte 3 - Notas de produção 3D

- **Pedra:** único objeto com brilho próprio. Material emissivo azul com uma partícula de onda na base. É o efeito mais importante do teaser.
- **Transformação:** shader com máscara radial, controlado por um único parâmetro de progresso (0 a 1) que cresce a partir da mão e diminui na volta. O efeito inteiro depende de um número, o que facilita a automação.
- **Árvores de cristal:** a mesma malha da árvore normal, com material translúcido que usa refração e dispersão. Evita modelar uma segunda versão.
- **Silhueta no reflexo:** malha simples e escura, fora da cena principal, que aparece só no reflexo do chão.
- **Mochila:** objeto simples com física de queda.
- **Câmera:** o giro em volta do viajante é o único movimento complexo. O resto é plano fixo.
- **Marca na mão:** pequeno emissor no modelo da mão, que pulsa com o mesmo ritmo da segunda pedra.
- **Personagem:** modelo de silhueta forte, já que quase não aparece de frente. A capa ajuda a vender a queda e a respiração.

## Parte 4 - Engine e ferramentas

**Engine recomendada:** Unreal Engine 5.
- Gratuita até US$ 1 milhão de receita, depois 5% de royalty.
- Teto visual mais alto para qualidade AAA. Godot é mais simples para aprender, mas fica atrás em 3D.
- Atenção: Unreal tem curva de aprendizado mais íngreme e fluxo mais visual (editor, Blueprints). Para o Claude Code, o ideal é combinar código C++ com configuração no editor.

**Ferramentas de modelagem:**
- Blender (gratuito): programa de modelagem controlado pelo Claude Code via script Python (bpy).
  - Forma recomendada: o Claude escreve um .py e roda: `blender --background --python scene.py`
  - Alternativa: Blender MCP (ahujasid/blender-mcp). Instalação: `claude mcp add blender uvx blender-mcp`. Atenção: permite executar código arbitrário dentro do Blender, usar só em projetos próprios.
- Substance 3D Painter (pago) ou texturas procedurais no Blender: materiais PBR de nível AAA.
- ZBrush ou Blender Sculpt (opcional): escultura humana para orgânicos e detalhes finos.
- MetaHuman (gratuito na Unreal): base de personagens humanos realistas, se precisar no futuro.

**Limite honesto:** o Claude faz bem geometria procedural, objetos hard-surface, materiais e cenas por código. Personagens orgânicos e detalhes finos ainda precisam de escultura humana para chegar a nível AAA.

## Parte 5 - Skills e APIs

- Skill de Blender de terceiros: major-ai-skills/blender (https://unpkg.com/major-ai-skills@2.3.0/skills/blender/SKILL.md). Cobre bpy, Geometry Nodes, Cycles e EEVEE. Antes de instalar, passar pelo anthropic-skills:vet-before-install (é código de terceiros que o Claude executa).
- Skill próprio (a criar): ensina o Claude o fluxo de modelagem do projeto: escala (1 unidade = 1 metro), contagem de polígonos por categoria, nomenclatura de objetos, UV, exportação .fbx para Unreal, e checklist de validação antes de exportar.
- Documentação: dar ao Claude uma cópia da documentação do bpy para consulta, porque o agente trabalha melhor com a API no contexto.

## Parte 6 - Fluxo de trabalho sugerido

1. Blockout: Claude monta a forma básica com primitivas via script, com medidas reais.
2. Refino procedural: modificadores, Geometry Nodes e booleanos para detalhes mecânicos e arquitetônicos.
3. Escultura (humana): orgânicos e detalhes finos.
4. Materiais PBR: texturas em 4K, com roughness, metallic e normal map.
5. Validação automatizada: Claude confere contagem de polígonos, escala, UVs e nomes antes de exportar.
6. Importação na Unreal: exportação .fbx com skill padronizado.
7. Prototipagem do teaser: blockout com caixas cinzas para validar ritmo, depois troca pelos assets finais.

## Parte 7 - Primeiro prompt para o Claude Code

> Vamos criar o teaser 3D "O Toque" em Unreal Engine 5. Leia o arquivo roteiro_o_toque.md (ou este documento inteiro) antes de começar.
>
> Passo 1 - Planejamento (não escreva código ainda):
> - Liste as cenas do roteiro com a duração de cada uma.
> - Liste todos os assets 3D necessários (personagem, pedra, árvores normais e de cristal, chão, folhas, mochila, silhueta, segunda pedra, marca na mão).
> - Para cada asset, diga se será modelado por script no Blender, se será um efeito de shader/partícula na Unreal, ou se precisa de escultura humana depois.
> - Proponha a estrutura de pastas do projeto.
>
> Passo 2 - Me mostre o plano e espere minha aprovação antes de executar qualquer coisa.
>
> Regras para o projeto:
> - Unidades: 1 unidade = 1 metro.
> - Nomes de objetos em inglês, sem espaços, no formato Categoria_Nome_Variante (ex.: Tree_Oak_01, Rock_Glow_01).
> - Nada de modelos gratuitos ou de bibliotecas livres: todos os modelos devem ser criados neste projeto.
> - Todo asset deve ter contagem de polígonos registrada em um arquivo de controle.

Depois de aprovado o plano, o próximo prompt será o blockout do cenário no Blender via script.

## Parte 8 - Perguntas em aberto

- Você já tem experiência com Unreal ou Blueprints, ou quer um caminho de aprendizado do zero?
- O teaser será de 26 segundos (com título) ou 20 segundos (versão curta)?
- Quer que a versão final tenha áudio gerado, ou só trilha e efeitos a serem feitos depois?
