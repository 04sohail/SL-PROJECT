# Brief: rigged 3D signer character (sign-language avatar)

## What we need
One stylised 3D character, built from the attached concept image (`character.png`), rigged so a
sign-language animation system can drive the hands, arms, upper body and face.
Used for video rendering of sign-language content (health information), so the hands and face must read clearly.

## Style
Friendly, soft 3D-cartoon look as in the concept: blue short-sleeve shirt, brown hair, large head,
warm skin tone, simple clean shading. Waist-up is the main view; full body modelled to the hips at least.

## Technical requirements
- Format: `.blend` (Blender 4.2+ / 5.x) plus `.fbx` and `.glb` exports. Mesh topology suitable for deformation.
- Skeleton: humanoid biped, **A-pose rest pose**, hands open, fingers slightly spread.
- **Hands: 15 finger bones per hand** (3 per finger, thumb included), clean weights so fingers bend without collapsing; thumb can oppose the fingers.
- Arms: clean shoulder/elbow/wrist deformation; forearm twist.
- **Face: 40+ shape keys** (ARKit-52 naming preferred): jaw open, mouth shapes (visemes), smile/frown, cheek puff, brow up/down/inner, eye blink L/R, eye look in four directions, nose scrunch. Eyes and eyelids must support clear blinks and eyebrow movement (brows carry grammar in sign languages).
- Hair: moves naturally. Either bone chains or Blender hair/cloth-ready setup (describe which). Shirt: no clipping during arm movement.
- Bone names documented (a simple list), consistent L/R naming (`.L` / `.R`).
- Materials: Principled BSDF / PBR, textures included, works in Blender Cycles and EEVEE.
- Full rights: we need a licence to use, modify and commercially use the model and variants (e.g. recolouring, a second character in the same style). State clearly in the offer.

## Deliverables
1. Rigged character files (formats above) and texture files.
2. A short test animation: both hands doing open/close, each finger separately, a wave, brow raise, blink, jaw open.
3. Bone and shape-key list.
4. Source/work files.

## Acceptance
We load the rig into our Blender pipeline and drive it from motion data. Accept if fingers bend independently
without breaking the mesh, the face shapes are clearly readable on a rendered still, and the arms reach
the face and chest without collapsing.

## Timeline and budget
Timeline: 2 to 4 weeks, with a work-in-progress check after week 1. Budget: ask for a quote.
Optional second job: one more character in the same style (female or different skin tone) reusing the rig.
