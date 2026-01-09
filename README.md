# SD1.5 -> Flux.2 Frankenflow

> **[🔴 View the Live Gallery Here](https://fngarvin.github.io/sd1.5-flux-hybrid/)**

**A Latent Space "Stress Test"**

This repository documents an experiment exploring the boundaries between **Stable Diffusion 1.5** (used for initial composition and style anchoring) and **Flux.2** (used for high-fidelity refinement).

The goal was to test how two models with different training biases resolve conflicts between "Style" and "Object."

## The Experiment

The workflow essentially forces a collision between two models:
1.  **The Anchor (SD1.5):** Generates a heavily stylized, abstract base image using the name of a specific artist.
2.  **The Refiner (Flux.2):** Receives the noisy, stylized base and is tasked with refining it into a "Dragonfly" without knowledge of the original artist token.

### The Question
Does the refiner respect the abstract style of the anchor, or does its bias toward 3D realism override the art?

* **Native Synergy:** When Flux's bias (Vector/Creature/Metal) aligns with the artist (Hattori, Harper, Giger), the results are seamless.
* **The Sticker Effect:** When Flux rejects the 2D nature of the art (Monet, Picasso), it pastes a realistic 3D dragonfly on top, creating a "sticker" effect.

## Attribution & Educational Use

**This project is a technical study of model behavior.**

All artist names used in prompts are for research and educational purposes to test the model's ability to recall and blend style tokens. This repository claims no ownership over the styles represented.

We strongly encourage viewers to explore and support the original human artists whose work defines these styles.

## Repository Structure

* [`media/`](./media): The generated output images.
* [`gallery_builder.py`](./gallery_builder.py): A Python script that scans the media folder and generates the static HTML gallery.
* [`rename.rb`](./rename.rb): A Ruby script intended for drag and drop of freshly created images to rename them according to the artist used in the prompt.
* [`index.html`](./index.html): The generated gallery source code.
* [`flux2_plus_sd1.5_workflow.json`](./flux2_plus_sd1.5_workflow.json): The ComfyUI workflow used to generate these images.

## Usage

To rebuild the gallery (e.g., if you add new images to `media/`):

```bash
python gallery_builder.py
```

To test [the workflow](./flux2_plus_sd1.5_workflow.json):

![Workflow Example](./workflow_example.png)

Prompt for style and weight in the top text field of the SD1.5 panel. This bit is only seen by SD1.5. The second field is seen by both models.

## Credits

* **Experiment & Curation:** FNGarvin
* **Tools:** ComfyUI, Stable Diffusion 1.5, Flux.2
