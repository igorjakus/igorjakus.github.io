---
title: How Vision-Language Models Learn to Act
date: 2026-12-02
image: og.png
description: How a language model learns to read screenshots and operate a computer through tool calls.
---
## A diamond by morning

On 6 September 2026, three days after OpenAI released GPT-6 Astra, [Wuyang Zhou posted](https://x.com/wuyang_zhou/status/2096548032128942370) that he had asked the model to mine a diamond in Minecraft using computer use, and then went to sleep. In the morning the diamond was in the agent's inventory. The post has since passed 4 million views.

<figure>
<video src="minecraft.mp4" poster="minecraft.jpg" controls muted playsinline preload="none" aria-label="GPT-6 Astra opens its Minecraft inventory and finds the diamond"></video>
<figcaption>The last seconds of the run: the agent opens its inventory and the diamond is there. Video: <a href="https://x.com/wuyang_zhou/status/2096548032128942370">Wuyang Zhou</a>.</figcaption>
</figure>

The model had no Minecraft API and no access to the game state. It saw only screenshots, the same pixels a human player sees, and answered with mouse and keyboard actions.

The model doing this is a vision-language model (VLM) working as an agent.

## What a VLM does

A VLM takes images and text as input and produces text. Show it a dog on a sofa and ask what the dog is sitting on, and it answers "A sofa." Point it at a street sign and it reads the words. The same skills let it read the total off a receipt or say which quarter grew fastest on a sales chart.

<figure>
<img src="vqa.png" alt="Two visual questions: a golden retriever on a grey sofa (What is the dog sitting on? A sofa.) and a NO PARKING sign (What does the sign say? No parking.)">
<figcaption>Two basic VLM skills: recognising what is in a picture, and reading text inside it.</figcaption>
</figure>

Turning a VLM into an agent takes surprisingly little. Its output is text, and if that text is a tool call such as `click(420, 180)`, the model can operate a computer.

## Pixels in, tool calls out

A computer-use agent runs a simple loop. It gets a screenshot, decides what to do and writes a tool call. A harness executes the call on a real or virtual machine and sends back the next screenshot. OpenAI's [Computer-Using Agent](https://openai.com/index/computer-using-agent/) works exactly like this: it reads raw pixels, reasons over its past screenshots and actions, and uses a virtual mouse and keyboard until the task is done.

<figure>
<svg class="diagram" viewBox="0 0 760 200" role="img" aria-label="An agent is a VLM in a loop: screenshot in, tool call out" font-size="11.5">
<defs><marker id="loop-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="arrowhead" d="M0 0L10 5L0 10z"/></marker></defs>
<text class="ink" x="24" y="32" font-size="15" font-weight="600">An agent is a VLM in a loop: screenshot in, tool call out</text>
<g class="wire" marker-end="url(#loop-arrow)">
<path d="M184 92H208"/><path d="M368 92H392"/><path d="M552 92H576"/><path d="M656 128V156H104V128"/>
</g>
<rect class="box" x="24" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="36" y="80" font-size="13" font-weight="600">Screenshot</text>
<text class="quiet" x="36" y="98">raw pixels of the</text>
<text class="quiet" x="36" y="114">current screen</text>
<rect class="box" x="208" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="220" y="80" font-size="13" font-weight="600">VLM</text>
<text class="quiet" x="220" y="98">reads it and plans</text>
<text class="quiet" x="220" y="114">the next step</text>
<rect class="hl" x="392" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="404" y="80" font-size="13" font-weight="600">Tool call</text>
<text class="ink" x="404" y="98">click(420, 180), type,</text>
<text class="ink" x="404" y="114">scroll, run code</text>
<rect class="box" x="576" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="588" y="80" font-size="13" font-weight="600">Harness</text>
<text class="quiet" x="588" y="98">executes the call</text>
<text class="quiet" x="588" y="114">on the machine</text>
<text class="quiet" x="380" y="176" text-anchor="middle">new screenshot, until the task is done</text>
</svg>
</figure>

Clicking is not the only tool. When Kimi K3 is trained on visual reasoning, it can write Python that crops, zooms or transforms the input image, and the resulting image comes back as a new observation.

The same happens when models build things. In [AA-3D](https://artificialanalysis.ai/articles/aa-3d), a benchmark Artificial Analysis launched in October 2026, each model gets a written brief and a sandbox with `code_exec` and `view_image` tools, and has to build an interactive three.js scene. People then vote on the results. Across the 19 models that can view images, the share of scenes in which a model looks at its own render within its first 20 turns correlates strongly with its rating ([Spearman 0.82, per Artificial Analysis](https://artificialanalysis.ai/articles/aa-3d)). Models that check their work early build better scenes.

<figure>
<img src="aa3d.png" alt="A playable pinball table and a rendered Kerr black hole, both written as code by a model">
<figcaption>Two AA-3D scenes: a playable pinball table and a Kerr black hole. Images: <a href="https://artificialanalysis.ai/articles/aa-3d">Artificial Analysis</a>.</figcaption>
</figure>

## From LLM to VLM

A modern VLM is a language model with an eye attached. The text path stays as it was: tokenizer, text embeddings, transformer. The image path adds three parts. Here I follow the [Kimi K3 technical report](https://github.com/MoonshotAI/Kimi-K3/blob/main/k3_tech_report.pdf).

<figure>
<svg class="diagram" viewBox="0 0 760 344" role="img" aria-label="An image becomes a run of tokens in the LLM context" font-size="11.5">
<defs><marker id="arch-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="arrowhead" d="M0 0L10 5L0 10z"/></marker></defs>
<text class="ink" x="24" y="32" font-size="15" font-weight="600">An image becomes a run of tokens in the LLM context</text>
<g class="wire" marker-end="url(#arch-arrow)">
<path d="M184 92H208"/><path d="M368 92H392"/><path d="M552 92H576"/><path d="M656 128V164H320V184"/><path d="M340 232V272"/>
</g>
<rect class="box" x="24" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="36" y="80" font-size="13" font-weight="600">Image</text>
<text class="quiet" x="36" y="98">cut into a grid</text>
<text class="quiet" x="36" y="114">of small patches</text>
<rect class="box" x="208" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="220" y="80" font-size="13" font-weight="600">Vision encoder</text>
<text class="quiet" x="220" y="98">ViT: every patch</text>
<text class="quiet" x="220" y="114">attends to all others</text>
<rect class="box" x="392" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="404" y="80" font-size="13" font-weight="600">Downsampling</text>
<text class="quiet" x="404" y="98">merge 2×2 neighbours</text>
<text class="quiet" x="404" y="114">4× fewer tokens</text>
<rect class="box" x="576" y="56" width="160" height="72" rx="8"/>
<text class="ink" x="588" y="80" font-size="13" font-weight="600">Projector</text>
<text class="quiet" x="588" y="98">small MLP into the</text>
<text class="quiet" x="588" y="114">LLM embedding space</text>
<rect class="box" x="24" y="184" width="160" height="48" rx="8"/>
<text class="ink" x="104" y="204" text-anchor="middle" font-size="13">“What is in”</text>
<text class="quiet" x="104" y="221" text-anchor="middle">text tokens</text>
<rect class="hl" x="200" y="184" width="240" height="48" rx="8"/>
<text class="ink" x="320" y="204" text-anchor="middle" font-size="13" font-weight="600">[image]</text>
<text class="quiet" x="320" y="221" text-anchor="middle">N projected image vectors</text>
<rect class="box" x="456" y="184" width="160" height="48" rx="8"/>
<text class="ink" x="536" y="204" text-anchor="middle" font-size="13">“this picture?”</text>
<text class="quiet" x="536" y="221" text-anchor="middle">text tokens</text>
<rect class="band" x="24" y="272" width="712" height="48" rx="8"/>
<text class="ink" x="380" y="301" text-anchor="middle" font-size="13" font-weight="600">Shared LLM backbone reads one sequence and writes the answer as text</text>
</svg>
</figure>

K3's encoder, MoonViT-V2, is a 27-layer vision transformer with about 0.4 billion parameters. It cuts the image into patches and turns each patch into an embedding that also records its position.

<figure>
<video src="patches.mp4" poster="patches.jpg" controls muted playsinline preload="none" aria-label="Animation: the image is cut into patches, laid out in a row, and each patch becomes an embedding with its position"></video>
</figure>

Each layer then lets every patch gather information from all the others. Most VLMs start from a separately pretrained image encoder; K3 trains its own from scratch, together with the LLM.

<figure>
<video src="attention.mp4" poster="attention.jpg" controls muted playsinline preload="none" aria-label="Animation: in each transformer layer every patch gathers information from all the others; the result folds back into a grid of features"></video>
</figure>

A pixel-shuffle step then folds every 2×2 block of features into one wider vector. Nothing is thrown away, but the image costs four times fewer tokens.

<figure>
<video src="pixel-shuffle.mp4" poster="pixel-shuffle.jpg" controls muted playsinline preload="none" aria-label="Animation: a 4×4×d grid of features is folded into 2×2×4d, then flattened into a sequence of four tokens"></video>
</figure>

Finally, a lightweight MLP projects each vector into the LLM's embedding space.

The projected vectors are placed exactly where the image appears in the prompt, between ordinary text embeddings, and the shared backbone reads it all as one sequence.

## Training

Kimi K3 learns in three stages: pretraining, supervised fine-tuning (SFT) and reinforcement learning (RL).

**Pretraining.** The model reads text, images and video mixed together and has one job: predict the next token. Show it a photo of a dog on a sofa followed by "A dog is sitting on a". To guess "sofa", it has to look at the picture, so the error trains the vision encoder, the projector and the LLM together. The data also includes text inside images, coordinates (so the model learns to point at things) and code paired with what it renders: SVGs, web pages, games, 3D scenes.

<figure>
<img src="pretraining.png" alt="Pretraining example: a photo of a dog on a sofa plus the text 'A dog is sitting on a'; the model predicts 'sofa', and the loss sends gradients back through the shared backbone, the MLP projector and MoonViT-V2">
</figure>

**Supervised fine-tuning (SFT).** Next, the model copies worked examples of agent tasks. Earlier Kimi models generate them; automatic checks and human annotators filter them. Only the model's own steps, in green below, are trained on. The instruction, the screenshot and the tool result come from outside.

<figure>
<img src="sft.png" alt="SFT example: user instruction Click Save, a screenshot, the assistant's tool call click(420, 180), the tool result Saved, and the assistant's final answer Done">
</figure>

**Reinforcement learning (RL).** Now there is nothing to copy. The model tries the same task several times, and a program checks which attempts actually succeeded. The better attempts get reinforced ([GRPO](https://arxiv.org/abs/2402.03300) works this way). Only the final result is rewarded, never a single click or screenshot, so the model has to work out for itself when looking at the screen is worth it.

<figure>
<video src="rl.mp4" poster="rl.jpg" controls muted playsinline preload="none" aria-label="Animation: the model samples several attempts that mix inspecting the screen and acting, a verifier scores the outcomes, the rewards are compared and the policy is updated"></video>
<figcaption>Only the outcome is scored. After each update, useful screen checks show up more often.</figcaption>
</figure>

## Seeing helps reading

Visual training can improve performance on tasks that contain no images at all.

An early hint came from [Kosmos-1](https://arxiv.org/abs/2302.14045) (Huang et al., 2023). It was asked purely textual questions about visual common sense, such as whether a sofa is larger than a cat or what colour the sky is, and it beat a text-only LLM baseline on all three datasets.

| Dataset (zero-shot accuracy, %) | Text-only LLM | Kosmos-1 |
| --- | --- | --- |
| RelativeSize (object size) | 92.7 | 94.2 |
| MemoryColor (object colour) | 61.4 | 76.1 |
| ColorTerms (object colour) | 63.4 | 73.1 |

[Zhang et al. (2026)](https://arxiv.org/abs/2607.09657) ran a cleaner test. They took a pile of scientific PDFs and kept training two copies of the same model, Qwen 3.5, on it. One copy read the papers as extracted text, the other looked at screenshots of the pages; the rest of the data, the training recipe and the fine-tuning stayed the same. Then both took text-only exams. The copy that saw the pages as images scored higher on all four exams. Reading the plain text even made GPQA Diamond slightly worse than before.

| Benchmark (metric) | Before | PDFs as text | PDFs as images |
| --- | --- | --- | --- |
| MMLU-Pro (pass@1) | 82.31 | 83.91 | **85.09** |
| GPQA Diamond (avg. pass@8) | 77.84 | 76.24 | **79.29** |
| AIME 2025 (avg. of 32 runs) | 81.56 | 89.58 | **90.21** |
| HLE (pass@1) | 14.39 | 15.70 | **16.67** |

A plausible reason is that tables, formulas and layout survive in a picture of a page but are often mangled when the page is converted to text.

## What to remember

- **Architecture:** a VLM is a vision encoder, a projector and an LLM. Images become a sequence of vectors that sit in the same context as text.
- **Tool calls:** an agent is a VLM in a loop, with screenshots in and tool calls out. Training on outcomes teaches it when looking pays off.
- **Transfer:** learning from visual information can help even when the test contains only text.

The diamond in the agent's inventory is a fun demo, but it rests on these three ideas.

## Sources

- Wuyang Zhou, [post on X](https://x.com/wuyang_zhou/status/2096548032128942370), 6 Sep 2026, and [Shazoo coverage](https://shazoo.ru/2026/09/07/190213/ii-gpt-6-astra-dobyl-almaz-v-minecraft-za-noc-napriamuiu-upravliaia-kompiuterom)
- [Windows Forum](https://windowsforum.com/news/gpt-6-astra-minecraft-setback-was-a-recovery-failure.444642/), on the GPT-6 Astra release date
- OpenAI, [Computer-Using Agent](https://openai.com/index/computer-using-agent/)
- Artificial Analysis, [AA-3D](https://artificialanalysis.ai/articles/aa-3d)
- Moonshot AI, [Kimi K3 technical report](https://github.com/MoonshotAI/Kimi-K3/blob/main/k3_tech_report.pdf), §2.4, §3.1, §3.3, §4.1, §4.2
- Shao et al. (2024), [DeepSeekMath (GRPO)](https://arxiv.org/abs/2402.03300)
- Huang et al. (2023), [Kosmos-1](https://arxiv.org/abs/2302.14045), Table 16
- Zhang et al. (2026), [Scalable Visual Pretraining for Language Intelligence](https://arxiv.org/abs/2607.09657), Table 1
