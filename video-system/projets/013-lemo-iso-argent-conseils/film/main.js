const cv = document.getElementById('c'), g = cv.getContext('2d');
for (const w of [400, 500, 600, 700]) await document.fonts.load(`${w} 40px Jost`);
const tl = await (await fetch('timeline.json')).json();
const logo = new Image(); logo.src = 'logo.png'; await logo.decode();
const film = await import('./film.js');
film.setup(tl, logo);
window.DUR = film.DUR; window.EV = film.events(); window.TEXTS = film.texts;
window.render = t => { g.setTransform(1, 0, 0, 1, 0, 0); film.render(g, t); };
window.READY = true;
