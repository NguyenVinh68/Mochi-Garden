const SPECIES = {
  cat:       { fur: '#f4dfc2', shade: '#dfc19c', edge: '#9a7256', belly: '#fff4e4', eye: '#6f805d' },
  rabbit:    { fur: '#f6eadb', shade: '#decdbb', edge: '#9b7d70', belly: '#fff8ef', eye: '#708563' },
  panda:     { fur: '#f4f0e7', shade: '#d7d4ce', edge: '#55505a', belly: '#fffdf5', eye: '#536e5c' },
  fox:       { fur: '#ed9a5b', shade: '#d57749', edge: '#8f4d3c', belly: '#fff2dc', eye: '#6f8056' },
  lamb:      { fur: '#f5ead4', shade: '#dfcfb1', edge: '#a28a70', belly: '#fff8e9', eye: '#7a8061' },
  otter:     { fur: '#bd815f', shade: '#95634b', edge: '#69493d', belly: '#f7dfc3', eye: '#71845e' },
  owl:       { fur: '#c99a68', shade: '#a7754b', edge: '#70523f', belly: '#fff0d1', eye: '#75805a' },
  guinea:    { fur: '#deb887', shade: '#c58e66', edge: '#895d49', belly: '#fff0db', eye: '#78805b' },
  seal:      { fur: '#c7d4d4', shade: '#9eb5b8', edge: '#697f83', belly: '#f7fbf6', eye: '#65785a' },
  dragon:    { fur: '#8ccbbb', shade: '#63a89d', edge: '#457b78', belly: '#e4f7df', eye: '#607d54' },
  corgi:     { fur: '#edb365', shade: '#d48a4e', edge: '#8d5d40', belly: '#fff1d7', eye: '#78815a' },
  hedgehog:  { fur: '#d29a76', shade: '#aa7059', edge: '#704b4b', belly: '#ffefd8', eye: '#68784f' },
  alpaca:    { fur: '#eee0c5', shade: '#d2bf9b', edge: '#9a8269', belly: '#fff8e8', eye: '#79835d' },
  bear:      { fur: '#c28a61', shade: '#9c694b', edge: '#694b3b', belly: '#fbe8ce', eye: '#74825a' },
  lobster:   { fur: '#ef8879', shade: '#d95d5b', edge: '#984c50', belly: '#ffe8d8', eye: '#647d59' },
  unicorn:   { fur: '#dfc7ed', shade: '#bc9dd7', edge: '#80689d', belly: '#fff3fc', eye: '#657b59' },
  frog:      { fur: '#abd786', shade: '#80b56b', edge: '#557f50', belly: '#f3fbdc', eye: '#617c4f' },
  squirrel:  { fur: '#d99a5a', shade: '#b87446', edge: '#79503c', belly: '#fff0d5', eye: '#738058' },
  penguin:   { fur: '#7189a6', shade: '#506b88', edge: '#354b63', belly: '#fbfaf3', eye: '#627c59' },
  dino:      { fur: '#9dc77e', shade: '#76a45f', edge: '#4f754f', belly: '#f3f9d9', eye: '#657e50' },
};

const OUTFITS = {
  strawberry: { cloth: '#e95a6c', shade: '#bd3855', trim: '#ff9b96', accent: '#a8ce70', pale: '#fff0e8', symbol: 'strawberry' },
  peach:      { cloth: '#f1a18b', shade: '#c96969', trim: '#ffd0ab', accent: '#83b77b', pale: '#fff1e6', symbol: 'peach' },
  rainbow:    { cloth: '#8ac8de', shade: '#6096c5', trim: '#f3cc6a', accent: '#f28aa7', pale: '#eaf7fa', symbol: 'rainbow' },
  starlight:  { cloth: '#7772b3', shade: '#4c4a83', trim: '#c8baf0', accent: '#f5d77d', pale: '#f0effb', symbol: 'star' },
  mushroom:   { cloth: '#d45d61', shade: '#a33d50', trim: '#ffd0ac', accent: '#fff0d1', pale: '#fff0e5', symbol: 'mushroom' },
  cookie:     { cloth: '#c79764', shade: '#91603f', trim: '#edcf99', accent: '#f5e4bd', pale: '#f8f1e6', symbol: 'cookie' },
  daisy:      { cloth: '#8ab875', shade: '#5e875b', trim: '#f2db7a', accent: '#fff2bd', pale: '#f2f5df', symbol: 'daisy' },
  heart:      { cloth: '#e985a3', shade: '#bd547d', trim: '#ffc4d0', accent: '#f9e4d9', pale: '#fcecf1', symbol: 'heart' },
  moon:       { cloth: '#758bbb', shade: '#4c6395', trim: '#b6c6ee', accent: '#f3dc83', pale: '#edf0fb', symbol: 'moon' },
  rainboots:  { cloth: '#dfbe53', shade: '#a78738', trim: '#f9e69d', accent: '#73c2ce', pale: '#edf5ef', symbol: 'boots' },
};

const RARITY = {
  common:    { label: 'MẦM NON', color: '#a9c7ac' },
  uncommon:  { label: 'LÁ NON', color: '#aab7d6' },
  rare:      { label: 'NỤ HOA', color: '#d6a0b1' },
  epic:      { label: 'HOA NỞ', color: '#d0b17c' },
  legendary: { label: 'TINH TÚ', color: '#d1ae58' },
};

const EAR_SHAPES = {
  cat: '<path d="M105 222 Q83 182 96 112 Q101 91 116 111 L157 166Z M315 222 Q337 182 324 112 Q319 91 304 111 L263 166Z"/>',
  rabbit: '<path d="M139 182 Q112 114 120 43 Q124 17 143 36 Q169 69 165 177Z M281 182 Q308 114 300 43 Q296 17 277 36 Q251 69 255 177Z"/>',
  panda: '<circle cx="112" cy="161" r="39"/><circle cx="308" cy="161" r="39"/>',
  fox: '<path d="M104 218 Q78 164 93 92 Q98 69 114 91 L166 156Z M316 218 Q342 164 327 92 Q322 69 306 91 L254 156Z"/>',
  lamb: '<path d="M110 231 Q75 209 83 174 Q85 147 111 151 Q110 112 144 123 Q167 85 198 117 Q221 83 247 117 Q281 91 300 135 Q337 127 335 167 Q359 195 326 230Z"/>',
  otter: '<circle cx="112" cy="171" r="26"/><circle cx="308" cy="171" r="26"/>',
  owl: '<path d="M106 205 Q74 159 100 112 Q112 94 130 120 L165 163Z M314 205 Q346 159 320 112 Q308 94 290 120 L255 163Z"/>',
  guinea: '<ellipse cx="108" cy="173" rx="33" ry="28"/><ellipse cx="312" cy="173" rx="33" ry="28"/>',
  seal: '',
  dragon: '<path d="M115 177 Q80 139 105 91 Q114 75 129 105 L160 162Z M305 177 Q340 139 315 91 Q306 75 291 105 L260 162Z"/>',
  corgi: '<path d="M102 223 Q75 174 93 83 Q98 60 116 81 L167 151Z M318 223 Q345 174 327 83 Q322 60 304 81 L253 151Z"/>',
  hedgehog: '<path d="M91 222 L75 176 L111 188 L96 131 L137 161 L136 103 L174 149 L190 85 L214 144 L249 96 L249 157 L293 123 L278 183 L328 169 L307 226Z"/>',
  alpaca: '<path d="M116 206 Q94 158 105 80 Q109 60 126 81 L166 153Z M304 206 Q326 158 315 80 Q311 60 294 81 L254 153Z"/>',
  bear: '<circle cx="112" cy="160" r="37"/><circle cx="308" cy="160" r="37"/>',
  lobster: '<path d="M155 158 C136 113 121 76 112 43 M265 158 C284 113 299 76 308 43" fill="none" stroke-width="13" stroke-linecap="round"/><circle cx="110" cy="41" r="14"/><circle cx="310" cy="41" r="14"/>',
  unicorn: '<path d="M108 207 Q77 164 94 91 Q99 68 116 90 L168 155Z M312 207 Q343 164 326 91 Q321 68 304 90 L252 155Z"/><path d="M210 151 L193 50 Q210 60 227 50Z"/>',
  frog: '<path d="M115 176 Q90 142 97 105 Q102 78 125 84 Q154 90 159 143 L177 176Z M305 176 Q330 142 323 105 Q318 78 295 84 Q266 90 261 143 L243 176Z"/>',
  squirrel: '<circle cx="112" cy="160" r="30"/><circle cx="308" cy="160" r="30"/>',
  penguin: '',
  dino: '<path d="M103 211 L82 174 L117 180 L111 138 L145 158 L151 116 L182 150 L208 99 L232 151 L271 118 L266 164 L310 142 L296 193 L327 186 L306 227Z"/>',
};

const TAILS = {
  cat: '<path d="M273 423 C354 425 360 353 316 359 C286 363 292 398 317 394" fill="none" stroke="{fur}" stroke-width="27" stroke-linecap="round"/>',
  rabbit: '<circle cx="299" cy="444" r="22"/>', panda: '<circle cx="300" cy="443" r="21"/>',
  fox: '<path d="M269 423 C350 406 368 460 328 484 Q302 492 285 465 Q316 471 324 448 Q304 439 281 456Z"/>',
  lamb: '<circle cx="298" cy="445" r="24"/>',
  otter: '<path d="M271 426 C337 422 342 467 300 480" fill="none" stroke="{fur}" stroke-width="22" stroke-linecap="round"/>',
  owl: '<path d="M264 423 Q306 433 299 473 L279 464Z"/>', guinea: '<circle cx="298" cy="445" r="16"/>', seal: '',
  dragon: '<path d="M270 414 Q338 415 337 460 L373 470 L342 496 L325 478 Q302 488 279 462Z"/>',
  corgi: '<path d="M274 423 Q318 411 325 447 Q307 458 285 447Z"/>',
  hedgehog: '<path d="M273 423 Q331 417 345 464 L309 480 Q290 460 276 457Z"/>',
  alpaca: '<path d="M270 426 Q318 424 312 468 Q290 480 276 456Z"/>',
  bear: '<path d="M270 425 Q307 417 319 449 Q299 464 279 451Z"/>',
  lobster: '<path d="M270 412 Q319 420 323 467 L296 490 L278 462Z"/>',
  unicorn: '<path d="M270 425 Q324 416 328 459 Q307 476 279 454Z"/>', frog: '',
  squirrel: '<path d="M276 414 C350 380 371 428 337 461 C366 459 359 496 323 488 C294 482 282 456 276 414Z"/>',
  penguin: '', dino: '<path d="M270 420 Q335 416 354 454 L382 464 L350 486 L335 469 Q307 480 281 458Z"/>',
};

function figureSvg(d) {
  const esc = (text) => String(text ?? '').replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' })[ch]);
  const s = SPECIES[d.species] || SPECIES.cat;
  const o = OUTFITS[d.outfit_key] || OUTFITS.strawberry;
  const r = RARITY[d.rarity] || RARITY.common;
  const id = String(d.sort_order || 1).padStart(3, '0');
  const eyeId = 'eye' + id;
  const fur = s.fur;
  const ear = EAR_SHAPES[d.species] || '';
  const tail = (TAILS[d.species] || '').replaceAll('{fur}', fur);

  let facePatch = '';
  if (d.species === 'panda') facePatch = '<ellipse cx="161" cy="267" rx="33" ry="43" fill="#48454c"/><ellipse cx="259" cy="267" rx="33" ry="43" fill="#48454c"/>';
  if (d.species === 'fox') facePatch = '<path d="M106 279 Q125 258 149 276 L174 327 Q143 334 116 312Z M314 279 Q295 258 271 276 L246 327 Q277 334 304 312Z" fill="#fff2dc" opacity=".94"/>';
  if (d.species === 'owl') facePatch = '<ellipse cx="161" cy="267" rx="43" ry="52" fill="#f8ecd4"/><ellipse cx="259" cy="267" rx="43" ry="52" fill="#f8ecd4"/>';
  if (d.species === 'otter' || d.species === 'seal') facePatch = '<ellipse cx="210" cy="318" rx="55" ry="36" fill="' + s.belly + '"/>';
  if (d.species === 'penguin') facePatch = '<ellipse cx="210" cy="325" rx="67" ry="49" fill="#fffaf0"/><path d="M197 311 Q210 300 223 311 L210 331Z" fill="#efbe5c" stroke="' + s.edge + '" stroke-width="3"/>';
  if (d.species === 'frog') facePatch = '<ellipse cx="127" cy="186" rx="38" ry="35" fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4"/><ellipse cx="293" cy="186" rx="38" ry="35" fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4"/>';

  let earInners = '';
  if (['cat', 'rabbit', 'fox', 'corgi', 'alpaca', 'unicorn'].includes(d.species)) {
    earInners = '<path d="M108 201 Q101 162 111 128 Q128 148 143 174Z M312 201 Q319 162 309 128 Q292 148 277 174Z" fill="#e9a6a1" opacity=".72"/>';
  } else if (['bear', 'panda', 'squirrel', 'otter'].includes(d.species)) {
    earInners = '<circle cx="112" cy="161" r="20" fill="#e7aaa0" opacity=".7"/><circle cx="308" cy="161" r="20" fill="#e7aaa0" opacity=".7"/>';
  }

  const eyes = '<g stroke="' + s.edge + '" stroke-width="4"><ellipse cx="164" cy="266" rx="28" ry="34" fill="#fffdf5"/><ellipse cx="256" cy="266" rx="28" ry="34" fill="#fffdf5"/><ellipse cx="164" cy="266" rx="21" ry="29" fill="url(#' + eyeId + ')" stroke="none"/><ellipse cx="256" cy="266" rx="21" ry="29" fill="url(#' + eyeId + ')" stroke="none"/><ellipse cx="164" cy="270" rx="12" ry="22" fill="#272c2a" stroke="none"/><ellipse cx="256" cy="270" rx="12" ry="22" fill="#272c2a" stroke="none"/></g><ellipse cx="157" cy="255" rx="8" ry="11" fill="#fff"/><ellipse cx="249" cy="255" rx="8" ry="11" fill="#fff"/><circle cx="174" cy="277" r="4" fill="#fff" opacity=".92"/><circle cx="266" cy="277" r="4" fill="#fff" opacity=".92"/><path d="M136 225 Q151 214 170 221 M250 221 Q269 214 284 225" fill="none" stroke="' + s.edge + '" stroke-width="7" stroke-linecap="round" opacity=".72"/>';

  const nose = d.species === 'penguin'
    ? ''
    : '<path d="M202 307 Q210 300 218 307 Q216 316 210 318 Q204 316 202 307Z" fill="#a96166" stroke="' + s.edge + '" stroke-width="2"/><path d="M210 318 Q210 327 201 330 M210 327 Q220 330 225 323" fill="none" stroke="' + s.edge + '" stroke-width="3" stroke-linecap="round"/>';
  const grin = '<path d="M178 326 Q210 312 242 326 Q238 351 210 357 Q182 351 178 326Z" fill="#653a45" stroke="' + s.edge + '" stroke-width="3"/><path d="M185 323 Q193 327 201 323 L199 338 Q191 337 186 331Z" fill="#fff8e9"/><path d="M201 321 Q210 325 219 321 L217 339 Q210 336 203 339Z" fill="#fffdf3"/><path d="M221 323 Q229 327 236 323 L233 331 Q228 337 221 339Z" fill="#fff8e9"/><path d="M197 346 Q210 352 225 345 Q218 359 208 358 Q201 356 197 346Z" fill="#ef929f"/>';

  const stitches = [0, 1, 2].map((row) => {
    const y = 448 + row * 18;
    return [166, 190, 214, 238, 262].map((x) => '<path d="M' + x + ' ' + y + ' l6 6 6 -6" fill="none" stroke="' + o.trim + '" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" opacity=".95"/>').join('');
  }).join('');

  let badge = '';
  switch (o.symbol) {
    case 'strawberry': badge = '<path d="M210 440 C197 427 191 414 201 409 Q207 406 210 413 Q216 405 223 410 Q231 417 210 440Z" fill="#ea5264" stroke="' + o.shade + '" stroke-width="2.5"/><path d="M209 410 Q202 402 198 406 M211 410 Q220 401 224 407" fill="none" stroke="#81aa64" stroke-width="4" stroke-linecap="round"/><circle cx="204" cy="420" r="1.7" fill="#ffe8ae"/><circle cx="216" cy="424" r="1.7" fill="#ffe8ae"/>'; break;
    case 'peach': badge = '<circle cx="210" cy="423" r="16" fill="#ffbf9f" stroke="' + o.shade + '" stroke-width="2.5"/><path d="M210 408 Q207 423 211 438 M212 411 Q224 401 230 410 Q222 417 212 416" fill="none" stroke="#82b477" stroke-width="3" stroke-linecap="round"/>'; break;
    case 'rainbow': badge = '<path d="M194 433 Q210 414 226 433 M197 436 Q210 423 223 436 M201 439 Q210 432 219 439" fill="none" stroke-linecap="round" stroke-width="5"/><path d="M194 433 Q210 414 226 433" fill="none" stroke="#f184a0" stroke-width="5" stroke-linecap="round"/><path d="M197 436 Q210 423 223 436" fill="none" stroke="#f2c95e" stroke-width="5" stroke-linecap="round"/><path d="M201 439 Q210 432 219 439" fill="none" stroke="#75b987" stroke-width="4" stroke-linecap="round"/>'; break;
    case 'star': badge = '<path d="M210 405 L215 417 L228 418 L218 426 L221 439 L210 432 L199 439 L202 426 L192 418 L205 417Z" fill="#f5d77b" stroke="' + o.shade + '" stroke-width="2"/>'; break;
    case 'mushroom': badge = '<path d="M193 422 Q198 408 210 408 Q222 408 227 422Z" fill="#e76965" stroke="' + o.shade + '" stroke-width="2.5"/><path d="M207 422 L213 422 L216 438 L204 438Z" fill="#fff1d8" stroke="' + o.shade + '" stroke-width="2"/><circle cx="202" cy="417" r="2.5" fill="#fff4dc"/><circle cx="216" cy="415" r="2.5" fill="#fff4dc"/>'; break;
    case 'cookie': badge = '<circle cx="210" cy="423" r="16" fill="#dfb06f" stroke="' + o.shade + '" stroke-width="2.5"/><circle cx="203" cy="417" r="2.5" fill="#82543f"/><circle cx="216" cy="416" r="2.5" fill="#82543f"/><circle cx="207" cy="428" r="2.5" fill="#82543f"/><circle cx="218" cy="430" r="2" fill="#82543f"/>'; break;
    case 'daisy': badge = '<g fill="#fff4cd" stroke="#d5b75d" stroke-width="1"><ellipse cx="210" cy="410" rx="5" ry="10"/><ellipse cx="210" cy="436" rx="5" ry="10"/><ellipse cx="197" cy="423" rx="10" ry="5"/><ellipse cx="223" cy="423" rx="10" ry="5"/></g><circle cx="210" cy="423" r="5" fill="#edbd4d"/>'; break;
    case 'heart': badge = '<path d="M210 440 C204 432 191 424 195 415 Q199 406 210 416 Q220 406 225 415 Q230 426 210 440Z" fill="#ef6688" stroke="' + o.shade + '" stroke-width="2.5"/>'; break;
    case 'moon': badge = '<path d="M218 407 A18 18 0 1 0 229 436 A15 15 0 0 1 218 407Z" fill="#f6db7c" stroke="' + o.shade + '" stroke-width="2"/><circle cx="195" cy="434" r="2" fill="#fff"/>'; break;
    case 'boots': badge = '<path d="M198 410 Q204 406 208 411 L207 430 Q203 436 195 432Z M214 411 Q220 406 225 410 L227 432 Q219 436 215 430Z" fill="#68b9c5" stroke="' + o.shade + '" stroke-width="2.5"/><path d="M197 421 L207 421 M216 421 L226 421" stroke="#f8e18a" stroke-width="3"/>'; break;
  }

  let heldCharm = '';
  switch (o.symbol) {
    case 'strawberry': heldCharm = '<path d="M342 316 C332 307 328 298 336 294 Q341 292 343 298 Q349 291 354 296 Q360 303 342 316Z" fill="#ed5968" stroke="' + o.shade + '" stroke-width="2"/><path d="M341 296 Q337 291 334 293 M344 296 Q350 290 353 294" fill="none" stroke="#86b26a" stroke-width="3" stroke-linecap="round"/>'; break;
    case 'peach': heldCharm = '<circle cx="344" cy="303" r="12" fill="#ffc09e" stroke="' + o.shade + '" stroke-width="2"/><path d="M344 291 Q341 303 345 315 M345 295 Q354 287 358 294" fill="none" stroke="#82b477" stroke-width="2.5"/>'; break;
    case 'rainbow': heldCharm = '<path d="M333 309 Q344 293 355 309 M336 311 Q344 300 352 311 M339 313 Q344 307 349 313" fill="none" stroke-linecap="round" stroke-width="3.5"/><path d="M333 309 Q344 293 355 309" fill="none" stroke="#f184a0" stroke-width="3.5" stroke-linecap="round"/><path d="M336 311 Q344 300 352 311" fill="none" stroke="#f2c95e" stroke-width="3.5" stroke-linecap="round"/><path d="M339 313 Q344 307 349 313" fill="none" stroke="#75b987" stroke-width="3" stroke-linecap="round"/>'; break;
    case 'star': heldCharm = '<path d="M344 288 L348 298 L358 299 L350 305 L352 315 L344 310 L336 315 L338 305 L330 299 L340 298Z" fill="#f6d97e" stroke="' + o.shade + '" stroke-width="2"/>'; break;
    case 'mushroom': heldCharm = '<path d="M329 302 Q334 289 344 289 Q354 289 359 302Z" fill="#e96c68" stroke="' + o.shade + '" stroke-width="2"/><path d="M341 302 L347 302 L349 315 L339 315Z" fill="#fff0d2" stroke="' + o.shade + '" stroke-width="1.5"/><circle cx="337" cy="297" r="2" fill="#fff"/><circle cx="349" cy="296" r="2" fill="#fff"/>'; break;
    case 'cookie': heldCharm = '<circle cx="344" cy="302" r="12" fill="#dfb06f" stroke="' + o.shade + '" stroke-width="2"/><circle cx="339" cy="298" r="2" fill="#82543f"/><circle cx="349" cy="298" r="2" fill="#82543f"/><circle cx="342" cy="307" r="2" fill="#82543f"/>'; break;
    case 'daisy': heldCharm = '<g fill="#fff4cd" stroke="#d3b659" stroke-width="1"><ellipse cx="344" cy="291" rx="4" ry="7"/><ellipse cx="344" cy="313" rx="4" ry="7"/><ellipse cx="333" cy="302" rx="7" ry="4"/><ellipse cx="355" cy="302" rx="7" ry="4"/></g><circle cx="344" cy="302" r="4" fill="#edbd4d"/>'; break;
    case 'heart': heldCharm = '<path d="M344 315 C339 309 329 303 333 296 Q337 290 344 298 Q351 290 355 296 Q359 304 344 315Z" fill="#ef6688" stroke="' + o.shade + '" stroke-width="2"/>'; break;
    case 'moon': heldCharm = '<path d="M350 289 A14 14 0 1 0 359 311 A12 12 0 0 1 350 289Z" fill="#f6dc83" stroke="' + o.shade + '" stroke-width="2"/>'; break;
    case 'boots': heldCharm = '<path d="M336 291 Q341 288 345 292 L344 307 Q341 311 334 309Z M347 292 Q352 288 356 291 L358 309 Q351 311 348 307Z" fill="#69bbc6" stroke="' + o.shade + '" stroke-width="2"/><path d="M335 300 L344 300 M348 300 L357 300" stroke="#f8e18a" stroke-width="2.5"/>'; break;
  }

  let hat = '';
  if (d.outfit_key === 'mushroom') {
    hat = '<path d="M110 196 Q128 145 210 144 Q292 145 310 196 Q301 212 282 205 Q267 217 251 205 Q232 218 214 205 Q195 218 177 205 Q159 217 143 205 Q124 213 110 196Z" fill="#d4515a" stroke="' + s.edge + '" stroke-width="4"/><ellipse cx="165" cy="177" rx="8" ry="11" fill="#fff2dc"/><ellipse cx="211" cy="164" rx="10" ry="13" fill="#fff2dc"/><ellipse cx="260" cy="179" rx="7" ry="10" fill="#fff2dc"/>';
  } else if (d.outfit_key === 'starlight') {
    hat = '<path d="M122 204 Q210 174 298 204" fill="none" stroke="#625994" stroke-width="13" stroke-linecap="round"/><path d="M210 181 L215 192 L227 193 L218 201 L220 212 L210 206 L200 212 L202 201 L193 193 L205 192Z" fill="#f3d67d" stroke="#8972ac" stroke-width="2"/>';
  } else if (d.outfit_key === 'daisy') {
    hat = '<g fill="#fff4cc" stroke="#c4a95a" stroke-width="1.5"><ellipse cx="303" cy="199" rx="7" ry="13"/><ellipse cx="303" cy="223" rx="7" ry="13"/><ellipse cx="291" cy="211" rx="13" ry="7"/><ellipse cx="315" cy="211" rx="13" ry="7"/></g><circle cx="303" cy="211" r="6" fill="#efbf52"/>';
  } else if (d.outfit_key === 'heart') {
    hat = '<path d="M302 222 C297 216 288 210 292 203 Q296 198 302 205 Q309 198 313 203 Q317 211 302 222Z" fill="#ed7390" stroke="' + s.edge + '" stroke-width="2"/>';
  } else if (d.outfit_key === 'moon') {
    hat = '<path d="M301 194 A19 19 0 1 0 314 225 A16 16 0 0 1 301 194Z" fill="#f4d87e" stroke="#9b8055" stroke-width="2"/>';
  }

  const rarityColor = r.color;
  const label = esc(d.name);
  const subtitle = esc((d.friend_name || d.species || '').toUpperCase() + '  ·  ' + r.label);
  const background = '<rect x="14" y="14" width="392" height="622" rx="31" fill="#fffdf8" stroke="#d4e4d7" stroke-width="2"/><path d="M38 531 Q210 516 382 531" fill="none" stroke="#f1ede3" stroke-width="2"/>';

  return '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="650" viewBox="0 0 420 650"><title>' + label + '</title><desc>Figure sưu tầm phong cách đáng yêu, ' + esc(d.species) + ', trang phục ' + esc(d.outfit) + '.</desc>' +
    '<defs><radialGradient id="fur" cx="34%" cy="22%" r="85%"><stop offset="0" stop-color="#fff9ea"/><stop offset=".18" stop-color="' + s.fur + '"/><stop offset=".76" stop-color="' + s.shade + '"/><stop offset="1" stop-color="' + s.edge + '"/></radialGradient>' +
    '<linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1"><stop stop-color="' + o.trim + '"/><stop offset=".32" stop-color="' + o.cloth + '"/><stop offset="1" stop-color="' + o.shade + '"/></linearGradient>' +
    '<linearGradient id="plinth" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#e2f1e7"/><stop offset=".48" stop-color="#b8d1c5"/><stop offset="1" stop-color="#8daea5"/></linearGradient>' +
    '<radialGradient id="' + eyeId + '" cx="34%" cy="28%"><stop stop-color="#a4ad78"/><stop offset=".48" stop-color="' + s.eye + '"/><stop offset="1" stop-color="#344a3e"/></radialGradient>' +
    '<radialGradient id="glow" cx="50%" cy="38%"><stop stop-color="' + o.pale + '"/><stop offset="1" stop-color="#fffdf8" stop-opacity="0"/></radialGradient></defs>' +
    background + '<ellipse cx="210" cy="303" rx="183" ry="197" fill="url(#glow)"/><ellipse cx="210" cy="548" rx="113" ry="14" fill="#56483f" opacity=".14"/>' +
    '<g fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">' + tail + '</g>' +
    '<g fill="url(#fur)" stroke="' + s.edge + '" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">' + ear + '</g>' + earInners +
    '<g fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M151 374 Q124 382 124 417 Q124 443 145 455 L169 434 L166 391Z"/><path d="M269 382 Q300 380 310 353 Q317 333 330 326 Q342 323 349 335 Q357 348 345 359 L328 365 Q319 401 287 426 L264 414Z"/></g>' +
    '<path d="M143 412 Q132 444 148 453 L166 435" fill="none" stroke="url(#cloth)" stroke-width="25" stroke-linecap="round"/><path d="M277 409 Q305 391 318 363" fill="none" stroke="url(#cloth)" stroke-width="28" stroke-linecap="round"/><ellipse cx="342" cy="346" rx="17" ry="18" fill="url(#fur)" stroke="' + s.edge + '" stroke-width="3"/>' + heldCharm +
    '<g fill="url(#cloth)" stroke="' + o.shade + '" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M157 366 Q210 342 263 366 Q285 381 284 432 L280 488 Q278 500 263 502 L157 502 Q142 500 140 488 L136 432 Q135 381 157 366Z"/><path d="M154 378 Q133 389 135 420 Q137 440 153 447 L168 428 L166 388Z"/><path d="M266 378 Q286 385 290 409 Q293 429 279 438 L260 422 L256 390Z"/></g>' +
    '<path d="M158 372 Q210 393 262 372" fill="none" stroke="' + o.trim + '" stroke-width="12" stroke-linecap="round"/><path d="M145 480 Q210 491 279 480" fill="none" stroke="' + o.trim + '" stroke-width="5" opacity=".85"/>' + badge + stitches +
    '<g fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4"><path d="M165 492 Q160 515 165 533 Q168 543 193 541 Q204 540 204 530 L202 492Z"/><path d="M218 492 L216 530 Q216 541 230 542 Q253 544 257 533 L255 492Z"/></g>' +
    '<g fill="' + o.accent + '" stroke="' + o.shade + '" stroke-width="3"><path d="M153 522 Q178 515 203 525 L204 540 Q203 550 170 551 Q149 550 148 540Z"/><path d="M217 525 Q242 515 267 522 L272 540 Q272 550 250 551 Q218 551 216 540Z"/></g><path d="M153 540 Q177 547 201 539 M219 539 Q243 547 268 540" fill="none" stroke="#fff9e9" stroke-width="3"/>' +
    '<path d="M151 548 Q179 557 204 548 Q210 561 210 566 Q166 572 129 560Z" fill="url(#plinth)" stroke="#819f96" stroke-width="3"/><path d="M216 548 Q241 557 269 548 Q283 550 291 560 Q254 572 210 566Z" fill="url(#plinth)" stroke="#819f96" stroke-width="3"/><ellipse cx="210" cy="560" rx="82" ry="9" fill="none" stroke="#f7fff7" stroke-width="3"/><ellipse cx="210" cy="578" rx="98" ry="18" fill="url(#plinth)" stroke="#819f96" stroke-width="3"/><ellipse cx="210" cy="574" rx="82" ry="8" fill="none" stroke="#f6fff7" stroke-width="3"/>' +
    '<g fill="url(#fur)" stroke="' + s.edge + '" stroke-width="5" stroke-linejoin="round">' + (d.species === 'penguin' ? '<path d="M210 143 C277 143 329 195 329 263 C329 331 278 376 210 376 C142 376 91 331 91 263 C91 195 143 143 210 143Z"/>' : d.species === 'lamb' ? '<path d="M111 325 Q77 309 84 276 Q65 248 91 227 Q81 192 116 180 Q126 145 163 158 Q187 126 213 157 Q244 130 265 163 Q305 146 315 184 Q351 197 329 233 Q356 263 331 290 Q334 319 304 330Z"/>' : '<ellipse cx="210" cy="260" rx="121" ry="118"/>') + '</g>' +
    facePatch + eyes + '<ellipse cx="139" cy="309" rx="19" ry="10" fill="#ef9ca0" opacity=".58"/><ellipse cx="281" cy="309" rx="19" ry="10" fill="#ef9ca0" opacity=".58"/>' +
    '<path d="M114 226 Q129 183 162 169" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".36"/><ellipse cx="119" cy="248" rx="7" ry="13" fill="#fff" opacity=".32"/>' + nose + grin +
    '<path d="M164 161 Q177 137 195 157 Q210 128 226 157 Q243 136 258 161 Q245 177 228 166 Q211 181 197 166 Q179 179 164 161Z" fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4" stroke-linejoin="round"/><path d="M101 282 Q82 287 99 302 Q84 318 108 334 L129 315Z M319 282 Q338 287 321 302 Q336 318 312 334 L291 315Z" fill="url(#fur)" stroke="' + s.edge + '" stroke-width="4" stroke-linejoin="round"/>' + hat +
    '<path d="M164 390 Q151 407 154 427" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".26"/>' +
    '<text x="210" y="614" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#59444a" textLength="360" lengthAdjust="spacingAndGlyphs">' + label + '</text><text x="210" y="632" text-anchor="middle" font-family="Arial,sans-serif" font-size="9" font-weight="700" letter-spacing="1.1" fill="' + rarityColor + '">' + subtitle + '</text></svg>';
}
