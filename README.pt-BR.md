<p align="center">
  <img src="assets/banner.svg" alt="Claude Snap" width="100%">
</p>

[English](README.md) | **Português**

Ferramenta pequena para Windows que mostra a sua tela para o Claude Code. Você aperta uma tecla, arrasta sobre qualquer área da tela, e o caminho do PNG vai direto para a área de transferência, pronto para colar no chat.

## Como funciona

1. **Iniciar**: rode o script e deixe aberto em segundo plano.
2. **Capturar**: aperte `'` (apóstrofo) em qualquer lugar e arraste o mouse sobre a área que quer.
3. **Salvar**: a área vira `snap_AAAAMMDD_HHMMSS.png` em `~/.claude_snaps`.
4. **Colar**: o caminho do arquivo é copiado para a área de transferência. Cole no Claude Code para mostrar a imagem.

## Destaques

- **Uma tecla só**: sem Print Screen e sem salvar na mão.
- **Funciona em todos os monitores**: a captura cobre todas as telas conectadas.
- **Retorno visual**: mostra o tamanho da seleção enquanto você arrasta e um aviso no canto quando o arquivo é salvo.
- **Fácil de cancelar**: `Esc` cancela, e uma seleção minúscula é ignorada.
- **Tudo local**: sem acesso à rede. As capturas ficam no seu computador.

## Requisitos

- Windows 10 ou 11 e Python 3.10 ou mais novo.

## Como executar

```
git clone https://github.com/pedro-vignoli/claude-snap.git
cd claude-snap
pip install -r requirements.txt
python claude-snap.py
```

Para rodar sem a janela do console, use `pythonw claude-snap.py`. Para iniciar junto com o Windows, crie um atalho em `shell:startup`.

Se o `pynput` não estiver instalado, a janela mostra um botão `Capturar Agora` no lugar da tecla.

## Configuração

| Variável | O que faz |
|----------|-----------|
| `CLAUDE_SNAP_DIR` | Pasta onde as capturas são salvas (padrão `~/.claude_snaps`) |

A tecla de atalho fica no `claude-snap.py`.

## Estrutura

```
|-- claude-snap.py     janela, atalho, seleção e captura
|-- requirements.txt
`-- assets/
    `-- banner.svg
```

## Licença

[PolyForm Noncommercial 1.0.0](LICENSE). Livre para usar, modificar e compartilhar para fins pessoais e não comerciais. Vender ou usar comercialmente não é permitido.
