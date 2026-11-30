# Prompt — Reel pessoal (cola numa sessão nova do Claude Code)

Troca só o caminho do vídeo, o tema e a data de publicação.

```
/motion-reel

Edita o meu novo Reel pessoal para o Instagram @erikson_sequeira.

Vídeo: ~/Downloads/NOME-DO-VIDEO.mp4  (gravado no telemóvel, vertical, com teleponto)
Tema: [1–2 frases sobre o que falo]
Publicar: [dia] às 19:15 (Lisboa)
Língua: português de Portugal. Público: PALOP + Portugal, empreendedores.
CTA final: "Segue @erikson_sequeira"
Pasta do projeto: ~/Downloads/NOME-DO-VIDEO_reel/

Estilo: o mesmo do último Reel (referência Agently, refs/MOTION.md do projeto
~/Downloads/Teleprompter_reel) — espaço escuro com partículas, cartões de app que acendem,
pílulas de estado, acento azul-violeta #7C8CFF, cidades em drone (imagens geradas por IA).

Regras que já aprendemos (cumpre todas):
- Corta respirações e frases de enchimento ("deixa-me fazer uma pergunta…", "sabes qual é a parte mais interessante…").
- Mistura de cenas: ~60% ecrã dividido, ~25% grafismos/imagens em ecrã inteiro, ~10–15% só a cara.
- Nada de notificação no início; o vídeo abre comigo a dizer o gancho.
- O grafismo NUNCA repete o texto da legenda; se a frase aparece grande no ecrã, esconde a legenda nessa cena.
- Nas cenas "só cara" a legenda vai ao nível do peito (a minha cara fica a ~52% da altura do vídeo).
- Música da minha biblioteca ~/insta-palop/assets/music, audível mas por baixo da voz:
  volume -8 dB, ducking suave (ratio 1.6, limiar 0.15) — usa mix_music.sh do projeto anterior.
- Efeitos sonoros bem audíveis em cada grafismo (whoosh, pop, ding nos ✓, impacto, teclas) —
  usa build_sfx.py e a pasta sfx/ do projeto anterior.
- Legenda do post com SEO: palavra-chave pesquisável na 1.ª linha, 5 hashtags específicas.

Notas técnicas (problemas já resolvidos):
- Usa o Python de ~/insta-palop/.venv. Se o Whisper falhar por causa do "av", transcreve
  passando o áudio como array numpy (como em ~/insta-palop/ip/reel.py) e grava cut/words_src.json.
- Se o Remotion fechar o browser ("Target closed"), liga node_modules/.remotion/chrome-headless-shell
  ao de ~/insta-palop/reel-studio/node_modules/.remotion/.

Processo: mostra-me o plano de cenas em tabela → storyboard no leitor → pré-visualização →
espera pelo meu "aprovado" em cada fase → versão final.
No fim, copia o vídeo para ~/insta-palop/media/pessoal-AAAAMMDD/reel.mp4, escreve o reel.json
com a legenda, e agenda na agenda.json (_extras) para a hora que eu disser,
a substituir o reel_noite. Nunca publiques sem eu aprovar.
```

## Dicas para gravar
- Grava de dia, com luz de janela à tua frente (à noite fica escuro).
- Teleponto mesmo junto à lente, para não parecer que estás a ler.
- 45–60 segundos de fala; começa logo pelo gancho, sem "olá".
- Telemóvel na vertical, à altura dos olhos, num sítio sem eco.
