# Antigravity Bar

> Uma barra flutuante minimalista para conversar com o Antigravity CLI de qualquer tela no Linux, com capturador de área temático integrado.

![Status: ativo](https://img.shields.io/badge/status-ativo-8A63D2?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GTK 3 + WebKit2](https://img.shields.io/badge/GTK%203-WebKit2-4A86CF?style=for-the-badge&logo=gnome&logoColor=white)
![Linux GNOME](https://img.shields.io/badge/Linux-GNOME-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge)

<p align="center">
  <img src="docs/demo.gif" width="100%" alt="Demonstração do Antigravity Bar com iluminação Dark Glass + Neon Glow e captura de área em Canvas 2D">
</p>

<p align="center">
  <a href="https://github.com/juliosanzovodev/antigravity-bar/raw/main/docs/demo-4k.mp4"><strong>▶ Baixar / assistir à demonstração em alta definição (MP4)</strong></a>
</p>

**Antigravity Bar** é um widget flutuante de desktop em estilo **Dark Glass + Neon Glow 3D** para acionar o [Antigravity CLI (`agy`)](https://antigravity.google) sem precisar alternar para o terminal. Ele abre ancorado na parte inferior da tela, identifica a branch Git do projeto selecionado, permite capturar qualquer região da tela em um overlay próprio multi-monitor e mantém a conversa contínua acima da barra.

> **Estado atual:** a barra flutuante, o seletor de projetos/branch, a escolha de modelo e effort, a conexão a chats existentes, a colagem de imagens via `Ctrl+V`, o overlay temático multi-monitor em Canvas 2D (60 FPS) e o chat contínuo com o `agy` estão implementados e compatíveis com múltiplos ambientes Linux.

## Prévia do fluxo

```mermaid
flowchart LR
    A[Atalho global<br/>Ctrl + Shift + Espaço] --> B[Antigravity Bar<br/>ancorada na base da tela]
    B --> C{Anexar contexto visual?}
    C -->|Captura de área| D[Overlay Canvas 2D<br/>multi-monitor]
    C -->|Ctrl + V| E[Imagem do clipboard]
    C -->|Somente texto| F[Prompt direto]
    D --> G[Recorte PNG lossless<br/>0600 em XDG_RUNTIME_DIR]
    E --> G
    G --> H[Antigravity CLI<br/>--output-format stream-json]
    F --> H
    H --> I[Resposta em bolhas<br/>expansível acima da barra]
```

Imagine que você está testando uma tela no navegador e percebe um desalinhamento visual. Em vez de tirar um print manual, salvar, abrir o terminal e descrever o arquivo, você pressiona `Ctrl + Shift + Espaço`, seleciona a área diretamente no overlay temático e digita o ajuste desejado. O widget envia o recorte e o contexto do projeto/branch para o `agy` e exibe a resposta na mesma janela.

## O problema que o projeto resolve

Usar agentes de código via CLI é rápido, mas alternar janelas e lidar manualmente com capturas de tela quebra o ritmo durante ajustes de interface e depuração visual. O Antigravity Bar reúne esse fluxo em um único widget leve:

- **Acesso imediato:** instância única ativada por atalho global (`SIGUSR1` traz o foco sem abrir janelas duplicadas).
- **Posicionamento não intrusivo:** abre centralizada na parte inferior do monitor onde está o cursor e expande para cima quando o chat ou a prévia estão visíveis.
- **Capturador próprio e temático:** overlay fullscreen em `<canvas>` 2D com guias de precisão, seleção neon, **anotação rápida com setas/destaques** (segurando `Shift` ao soltar) e recorte PNG sem perda — apagando automaticamente o arquivo temporário do portal.
- **Respostas em tempo real (streaming) e Markdown:** consome `--output-format stream-json` com botão **Parar** (`■`) durante a execução, renderiza blocos de código com botão **Copiar**, negrito, títulos e listas de forma segura.
- **Contexto de repositório e chats:** seletor rápido com busca e navegação por teclado (`↑`/`↓`/`Enter`), leitura automática da branch Git, além de **conectar a um chat existente** (`--conversation`) carregando as últimas mensagens recentes do histórico local.
- **Modelo e Effort na barra:** escolha dinâmica do modelo (`agy models`) e do nível de raciocínio (`Low`, `Medium`, `High`, `XHigh`, `Max`) diretamente nas pílulas do rodapé, com persistência automática.
- **Compatibilidade multi-Linux:** funciona em GNOME, KDE Plasma, XFCE, Cinnamon e WMs com X11 ou Wayland/XWayland, com fallback visual limpo para ambientes sem compositor, `WEBKIT_DISABLE_DMABUF_RENDERER=1` para estabilidade em NVIDIA/Mesa e fallback de captura (`spectacle`, `xfce4-screenshooter`, `gnome-screenshot`, `grim`, `scrot`).
- **Segurança local:** recortes salvos com `umask 0o077` / `0600` em `$XDG_RUNTIME_DIR`, navegação externa bloqueada no WebView e renderização de mensagens com `textContent`.

## Requisitos

- Linux com ambiente gráfico **GNOME, KDE Plasma, XFCE, Cinnamon ou similar** (X11 ou Wayland; em Wayland, XWayland permite posicionamento exato na base da tela).
- **Antigravity CLI (`agy`)** instalado e autenticado.
- `python3`, `git`, `xdg-desktop-portal` (ou `spectacle` / `xfce4-screenshooter` / `gnome-screenshot` / `grim` / `scrot`) e os bindings GTK 3 / WebKit2 / Pillow.

No **Ubuntu / Debian**:

```bash
sudo apt update
sudo apt install -y \
  python3-gi \
  python3-pil \
  gir1.2-gtk-3.0 \
  gir1.2-webkit2-4.1 \
  xdg-desktop-portal \
  xdg-desktop-portal-gnome \
  git
```

> Em distribuições mais antigas onde `gir1.2-webkit2-4.1` não estiver disponível, instale `gir1.2-webkit2-4.0` — o script faz fallback automático entre `4.1` e `4.0`.

## Execute localmente

Clone o repositório e execute o instalador:

```bash
git clone https://github.com/juliosanzovodev/antigravity-bar.git
cd antigravity-bar
./install.sh
```

O script `install.sh`:

1. Instala o executável em `~/.local/bin/antigravity-bar` (`chmod 700`).
2. Cria o arquivo inicial `~/.config/antigravity-bar/config.json` (preservando se já existir).
3. Pergunta se você deseja registrar o atalho global **`Ctrl + Shift + Espaço`** no GNOME.

Para abrir manualmente pelo terminal:

```bash
~/.local/bin/antigravity-bar
```

## Configuração

Edite `~/.config/antigravity-bar/config.json` para cadastrar os seus projetos:

```json
{
  "cli_path": "~/.gemini/bin/agy",
  "theme": "neon-blue",
  "bottom_margin": 18,
  "timeout_seconds": 300,
  "projects": [
    {
      "name": "Meu App",
      "path": "~/projetos/meu-app"
    },
    {
      "name": "API Backend",
      "path": "~/projetos/api-backend"
    }
  ]
}
```

- **`cli_path`**: caminho do binário `agy` (se vazio, resolve automaticamente via `PATH` ou `~/.gemini/bin/agy`).
- **`theme`**: preset de cores do Neon Glow (`neon-blue`, `emerald`, `amber`, `rose` ou `mono`). Também pode ser trocado em tempo real pelo botão `✦` no rodapé.
- **`bottom_margin`**: distância em pixels da base da área útil do monitor.
- **`timeout_seconds`**: tempo máximo de espera por resposta do CLI (padrão: `300`).
- **`projects`**: lista de diretórios exibidos no seletor da barra (se omitida, usa o diretório atual). O último projeto usado é lembrado automaticamente.

## Atalhos e interações

| Ação | Como usar |
| --- | --- |
| Abrir ou focar a barra | `Ctrl + Shift + Espaço` (atalho global) |
| Capturar área da tela | Clique no ícone da câmera e arraste (anexa ao soltar) |
| Anotar captura (setas e destaques) | Segure `Shift` ao soltar a seleção (`Ctrl` alterna retângulo, `Ctrl+Z` desfaz, `Enter` anexa) |
| Colar imagem da área de transferência | `Ctrl + V` (quando há imagem copiada; texto cola normalmente) |
| Filtrar projetos, chats ou modelos | Abra a pílula, digite para filtrar, use `↑`/`↓` e `Enter` |
| Trocar tema Neon Glow | Clique no ícone `✦` no rodapé (ou defina `theme` no `config.json`) |
| Parar resposta em andamento | Clique no botão vermelho `■` ou pressione `Esc` |
| Cancelar captura | `Esc` ou botão direito do mouse |
| Mover o widget | Clique e arraste pela área da logo ou pelo rodapé |
| Enviar mensagem / continuar conversa | `Enter` ou botão `↑` |
| Fechar a barra | `Esc` ou botão `✕` |

## Arquitetura

| Componente | Responsabilidade |
| --- | --- |
| `antigravity-bar` (Python + GTK 3) | Ciclo de vida da janela sem moldura, instância única (`flock` + `SIGUSR1`), posicionamento X11/XWayland, leitura de branch Git e execução do CLI `agy` |
| Interface principal (WebKit2 + CSS) | Visual Dark Glass + Neon Glow 3D com bordas animadas, seletor de projeto, prévia de anexos e histórico de mensagens |
| Overlay de captura (WebKit2 + Canvas 2D) | Uma janela fullscreen por monitor, guias de precisão, seleção acelerada em `<canvas>` e recorte lossless a partir do `GdkPixbuf` original |
| Portal XDG (`org.freedesktop.portal.Screenshot`) | Captura silenciosa (`interactive=False`) com limpeza imediata do PNG temporário e fallback automático para o seletor interativo do sistema |

## Empacotamento `.deb`

Para gerar e instalar um pacote Debian/Ubuntu localmente:

```bash
./packaging/build-deb.sh 1.0.0
sudo apt install ./dist/antigravity-bar_1.0.0_all.deb
```

O pacote instala `/usr/bin/antigravity-bar`, o atalho `.desktop` no menu de aplicativos e o arquivo de exemplo em `/usr/share/antigravity-bar/config.example.json`.

## Testes

Execute a suíte de testes unitários localmente (não requer ambiente gráfico):

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- [x] **Barra flutuante sem moldura:** visual Dark Glass + Neon Glow 3D ancorado na base da tela com click-through XShape.
- [x] **Contexto de projeto e Git:** seletor configurável com busca, navegação por teclado e detecção automática de branch.
- [x] **Capturador temático próprio:** overlay multi-monitor em Canvas 2D (60 FPS) com modo de anotação (setas/destaques).
- [x] **Chat contínuo, streaming e Markdown:** `--output-format stream-json`, botão Parar (`■`), blocos de código com Copiar e prévia do histórico recente ao conectar em chats existentes.
- [x] **Seletor de Modelo e Effort:** carregamento assíncrono de `agy models` e escolha de nível de raciocínio (`--effort`).
- [x] **Compatibilidade multi-Linux e CI:** zero deprecation warnings, suporte a ambientes sem compositor, fallback de captura fora do GNOME e testes no GitHub Actions.
- [x] **Temas configuráveis:** 5 presets de cor do Neon Glow (`neon-blue`, `emerald`, `amber`, `rose`, `mono`) via `config.json` e seletor `✦` na barra.
- [x] **Empacotamento `.deb`:** script `packaging/build-deb.sh` validado em CI com entrada `.desktop` e dependências declaradas.

## Acompanhe o desenvolvimento

Ideias, relatos de uso em outras distribuições e contribuições são bem-vindos por meio das [issues](https://github.com/juliosanzovodev/antigravity-bar/issues).

---

Projeto independente e open source (licença [MIT](LICENSE)), sem afiliação oficial com o Google ou com a equipe do Antigravity.
