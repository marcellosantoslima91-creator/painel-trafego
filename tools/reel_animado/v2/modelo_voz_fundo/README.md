# Modelo de vídeo — voz + vídeo de fundo (base: Natal Con'feitos da Gih, 25/12/2026)

Aprovado pelo Marcello como **base para os próximos vídeos**.

## O formato
- Vertical 1080×1920, 30 fps, ~30–45 s.
- **Voz** em português de Portugal (ElevenLabs, voz "Telma" `uCBtvwOYi5Uhd2jayHfq`, modelo eleven_v4), **sem música**.
- **Fundo:** vídeo enviado pelo cliente, com margens cortadas (tira marcas de água), desfocado e com véu escuro ao centro (esconde textos que o vídeo já traga).
- **Texto animado por cima**, sincronizado com cada frase da voz: título grande Anton (branco + dourado metalizado), frases em Cormorant Garamond itálico, destaques em Great Vibes dourado, palavras que surgem uma a uma, logótipo dourado no fecho.
- Referência: `../reels/r16_natal_gih.html` (cenas, cores e animações).

## Passos
1. Escrever o texto da fala e gerar a voz (2 takes). O cliente descarrega a que prefere e envia o MP3 (a rede aqui não deixa descarregar do ElevenLabs).
2. Medir as pausas: `ffmpeg -i voz.mp3 -af silencedetect=noise=-32dB:d=0.18 -f null -` → acertar `window.S` e os tempos de cada `rise/pop` no HTML (voz começa aos 2 s).
3. Fundo: `./preparar_fundo.sh video_cliente.mp4 40 fundo.mp4`
4. Pré-visualizar frames: `KEYS="3 12 22 30 37" python3 render_alpha.py reels/<x>.html fundo.mp4 /tmp/prev`
5. Render final: `python3 render_alpha.py reels/<x>.html fundo.mp4 video.mp4`
6. Juntar a voz: `ffmpeg -i video.mp4 -i voz.mp3 -filter_complex "[1:a]adelay=2000|2000,apad,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t <D> final.mp4`

`render_alpha.py` esconde o fundo desenhado do HTML (cidade, gradiente, neve) e sobrepõe só o texto ao vídeo.
