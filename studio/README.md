# Studio

Renders the hero of the opening story to `assets/hero.json`. Only needed to change the character or their moves; the card itself never runs this.

Run everything from this folder. It needs Node, Python with Pillow, and Microsoft Edge on Windows (the path is in `serve.mjs`).

1. `mkdir m app`, then in `app`: `npm init -y` and `npm i three@0.170 @pixiv/three-vrm@3 esbuild`
2. Save the character as `m/HairSample_Male.vrm`: https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/HairSample_Male.vrm
3. Save one frame of `assets/fruit.json` as `fruit.webp`
4. `node serve.mjs shots.js 60 "w=602&only=front,back,data,weave,power,deck"` and `node serve.mjs shots.js 60 "w=482&only=find,chomp"`
5. `python pack.py ../assets/hero.json`

`hero.js` holds the character: colours, headband, cape, plaited ropes, the woven python and posing. `shots.js` holds each shot's poses and camera.

The character is a VRoid Studio sample model, marked CC0 (public domain) in the file, restyled here.
