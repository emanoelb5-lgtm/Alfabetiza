# Alfabetiza Pará — Seminário 2026

Projeto audiovisual em formato de livro animado, 16:9, para televisão.

## Versão 2

A edição utiliza tipografia manuscrita colorida, mantém as proporções dos vídeos (inclusive rotação indicada pelos metadados) e substitui o áudio original por uma trilha instrumental contínua. Todos os vídeos são exibidos na íntegra.

## Renderização

O motor genérico recebe um manifesto de páginas e mídias privadas já preparadas:

```sh
python render_pipeline.py manifest.json output.mp4 --music instrumental.wav
```

O renderizador completo da edição escolar é entregue separadamente. Não publique os registros escolares, imagens, vídeos ou dados de estudantes neste repositório público.
