# Three.js projection

The site includes the projection bundle from [Three.js 0.187.0](https://www.npmjs.com/package/three/v/0.187.0), under the [MIT license](three.LICENSE.txt). Three.js provides the orthographic camera, orbit transforms, color interpolation and projection of 3D points. Canvas 2D draws the projected geometry offline without requiring WebGL. The change plots and interaction code are in [space.js](../space.js).

To regenerate the bundle, with that version of three and esbuild installed, run from the project root.

```sh
esbuild three-entry.js --bundle --format=iife --global-name=LabThree --minify --outfile=docs/vendor/three-projection.js
```
