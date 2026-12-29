# Tutorial: preparar o computador para o teaser "O Toque"

Este tutorial é para ser seguido no computador com Windows 11. Ele não precisa de conhecimento técnico. Faça uma etapa de cada vez e, se algo não bater com o que está descrito, tire uma foto da tela e mande para quem está ajudando. As telas dos programas mudam de versão para versão, então os nomes dos botões podem ser um pouco diferentes do que está escrito aqui.

Tempo estimado: 2 a 4 horas, com boa parte do tempo sendo de download e instalação.

---

## Parte 1: programas para instalar

### 1.1 Blender (gratuito)
1. Acesse **blender.org** e clique em **Download**.
2. Escolha **Windows** e baixe o instalador (arquivo `.msi`).
3. Execute e clique em **Next** até **Install**.
4. Abra o Blender uma vez e feche. Isso cria as pastas de configuração.

### 1.2 Epic Games Launcher e Unreal Engine 5 (gratuito)
1. Acesse **epicgames.com**, crie uma conta (ou entre na que já existe).
2. Baixe e instale o **Epic Games Launcher** (é um programa que gerencia a Unreal).
3. Abra o Launcher, vá em **Unreal Engine** no menu da esquerda e clique em **Install**.
4. Escolha a **versão 5.x mais recente** (5.4 ou superior). Deixe as opções padrão e instale. Isso demora bastante e ocupa cerca de 60 GB, então confira se há espaço no HD.
5. Quando terminar, abra a Unreal e clique em **Create Project**.
   - Modelo: **Games > Blank** ou **Film/Video & Live Events > Cinematic**. Se houver dúvida, escolha **Blank**.
   - Nome do projeto: **OToque**.
   - Escolha onde salvar: dentro da pasta do projeto que você vai receber (veja a Parte 2).
   - Marque **Starter Content**: **não**.
   - Clique em **Create**.

### 1.3 Git e GitHub Desktop (para baixar o projeto)
1. Acesse **desktop.github.com** e instale o **GitHub Desktop**.
2. Entre com a conta do GitHub (ou crie uma, grátis).
3. Se preferir não usar o programa, pule este item e use o método do Passo 2.2.

---

## Parte 2: baixar o projeto

### 2.1 Pelo GitHub Desktop (recomendado)
1. Abra o GitHub Desktop e vá em **File > Clone repository**.
2. Escolha a aba **URL** e cole: `https://github.com/pedromjmiotto/o-toque`
3. Em **Local path**, escolha a **Área de Trabalho**.
4. Clique em **Clone**. A pasta **o-toque** aparece na Área de Trabalho.

### 2.2 Sem o GitHub Desktop
1. Abra no navegador: `https://github.com/pedromjmiotto/o-toque`
2. Clique no botão verde **Code** e depois em **Download ZIP**.
3. Clique com o botão direito no arquivo baixado, escolha **Extrair tudo** e escolha a Área de Trabalho.

A pasta do projeto fica em **Área de Trabalho\o-toque**.

---

## Parte 3: gerar os modelos no Blender (script pronto)

Os modelos são gerados por um script. Você não precisa editar nada, só executar.

1. Abra o **Prompt de Comando**: clique no menu Iniciar, digite `cmd` e pressione Enter.
2. Entre na pasta do projeto. Digite (troque o caminho se o seu usuário for diferente):
   ```
   cd "%USERPROFILE%\Desktop\o-toque"
   ```
   Se a área de trabalho estiver em outro lugar (por exemplo, OneDrive), use o caminho que aparece no Explorador de Arquivos.
3. Rode o script. Ajuste o caminho do Blender se a versão instalada for outra:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender\scenes\blockout_clearing.py
   ```
   Ao final deve aparecer uma linha com **OK:**. Se aparecer erro, copie o texto e mande para quem está ajudando.
4. Confira se funcionou: a pasta `blender\export\blockout` deve ter arquivos `.fbx`.

---

## Parte 4: baixar as animações (Mixamo)

O Mixamo é gratuito e precisa de uma conta Adobe grátis.

1. Acesse **mixamo.com** e entre (ou crie uma conta Adobe).
2. Procure e baixe estas animações, em formato **FBX**, com **With Skin** desligado (escolha **Without Skin** ao baixar):
   - **Reach** ou "Reaching" (alcançar algo com a mão): para o toque na pedra.
   - **Stumble Backward** ou "Stumble" (tropeçar para trás): para o tropeço.
   - **Falling** ou "Fall to Sit" (cair sentado): para a queda.
   - **Getting Up** ou "Stand Up" (levantar): para o final.
   - **Idle** (parado): para a espera.
   - **Walking** ou "Walk Cautious" (andar com cuidado): para o começo.
3. Salve tudo na pasta **o-toque\animation\source**. Crie uma pasta por animação, se quiser.
4. Anote o nome de cada animação e a página de onde baixou no arquivo `docs\anim_registry.csv` (ou mande a lista para quem está ajudando).

---

## Parte 5: gravar os gestos com o celular (mocap)

Só o celular é necessário. Nenhum equipamento especial.

1. Escolha um app de captura por vídeo: **Rokoko Vision**, **DeepMotion** ou **Move One** (todos têm versão gratuita ou teste). Crie a conta.
2. Prepare o local:
   - Celular apoiado a 3 ou 4 metros, na altura da cintura (use uma estante ou tripé).
   - Corpo inteiro no quadro, da cabeça aos pés.
   - Boa luz, fundo liso e roupa justa de cor diferente do fundo.
3. Grave estes gestos, cada um com duas ou três tentativas:
   - **Gesto 1 (cena 4):** tirar uma luva da mão direita, dedo por dedo. Comece e termine parado com os braços abertos por 2 segundos.
   - **Gesto 2 (cena 10):** puxar a mão com força, como se ela estivesse presa, com o corpo inteiro se inclinando para trás.
   - **Gesto 3 (cena 13, opcional):** sentar devagar e olhar a palma da mão.
4. Envie os vídeos pelo app e baixe os arquivos **FBX** que ele gerar.
5. Salve na pasta **o-toque\animation\source**, com nomes como `Mocap_Luva.fbx`.

---

## Parte 6: o personagem (MetaHuman)

Este passo é feito dentro da Unreal.

1. Abra o projeto **OToque** na Unreal.
2. Vá em **Edit > Plugins**, procure **MetaHuman** e marque. Clique em **Restart Now** quando pedir.
3. Abra **Fab** (botão no topo da Unreal ou no site fab.com) e baixe o **MetaHuman Creator**, se pedir.
4. Abra o **MetaHuman Creator** (pelo Quixel Bridge ou pelo navegador, em metahuman.unrealengine.com).
5. Crie um personagem: escolha um rosto, ajuste as proporções. Lembre que ele precisa ser um homem adulto de capuz, e que o rosto quase nunca aparece inteiro no teaser.
6. Envie o personagem para a Unreal, como indicado no próprio MetaHuman Creator.
7. Anote o nome do personagem no arquivo `docs\PLANO.md` ou mande para quem está ajudando.

---

## Parte 7: ativar os recursos necessários na Unreal

Dentro da Unreal, em **Edit > Plugins**, procure e marque (depois reinicie):
- **Python Editor Script Plugin** (necessário para os scripts do projeto)
- **Sequencer** (já vem ativado; só confirme)
- **Movie Render Queue** (para exportar o vídeo final)
- **Niagara** (efeitos de partículas; já vem ativado)

Depois, em **Edit > Project Settings > Plugins > Python**, marque **Developer Mode**. Reinicie a Unreal.

---

## Parte 8: rodar os scripts do projeto

Quando o projeto da Unreal estiver pronto (quem está ajudando vai avisar), o passo é:
1. Na Unreal, vá em **Tools > Execute Python Script** e escolha o arquivo indicado.
2. Deixe o programa terminar e leia a mensagem final. Se aparecer erro, tire uma foto da tela.

---

## Parte 9: o que mandar de volta

Quando terminar alguma parte, mande:
- uma **foto da tela** no ponto em que parou;
- o **texto de qualquer erro**;
- a **lista de arquivos** da pasta `o-toque\animation\source` (basta copiar os nomes).

---

## Vozes (parte separada, ainda por definir)

Esta parte **ainda não deve ser feita**. O roteiro é sem diálogo, então é preciso saber antes o que as vozes vão fazer: são sussurros da criatura, respiração, sons do personagem, ou outra coisa? Quando isso estiver definido, este espaço recebe o passo a passo do Google AI Studio.

Algumas regras para essa etapa, para já deixar combinadas:
- Use apenas vozes geradas pela própria ferramenta. Não use a voz de uma pessoa real sem autorização por escrito.
- Confira os termos de uso do Google sobre o uso comercial dos áudios gerados antes de publicar o teaser.
