import html
import json
import sys
from products import DEFAULT_PRODUCTS


SPECIES = {
    "cat":       ("#f3d7b6", "#d9b28f", "#b67e62", "#fff1db"),
    "rabbit":    ("#f5e5d4", "#d9c4b2", "#b18d83", "#fff5ea"),
    "panda":     ("#f3f1ec", "#d2d0cc", "#34323b", "#ffffff"),
    "fox":       ("#e88b4b", "#cf613d", "#8f3f36", "#fff0d8"),
    "lamb":      ("#f2e7d2", "#dccaaa", "#ad9278", "#fff8ed"),
    "otter":     ("#a96d4f", "#80513e", "#543d35", "#f2d5b2"),
    "owl":       ("#bd8a5b", "#956644", "#634638", "#f6e4bc"),
    "guinea":    ("#d6ab78", "#bd875f", "#8b5c49", "#fff0db"),
    "seal":      ("#b8c8ce", "#91aab2", "#617982", "#f3f7f5"),
    "dragon":    ("#79c5b3", "#4d9c91", "#376e78", "#dff8e9"),
    "corgi":     ("#e8a95d", "#cf8347", "#8a563c", "#fff1d7"),
    "hedgehog":  ("#c98b67", "#9c624f", "#65454b", "#f8e2c7"),
    "alpaca":    ("#e9d9bd", "#c9b28e", "#997f69", "#fff6e5"),
    "bear":      ("#b98058", "#936344", "#5d4638", "#f7e2c5"),
    "lobster":   ("#ed7868", "#d75251", "#8f3c4d", "#ffe2d4"),
    "unicorn":   ("#d6b7eb", "#ab84ce", "#755c9c", "#fff0fd"),
    "frog":      ("#9dce79", "#73a95b", "#4c794e", "#effbd7"),
    "squirrel":  ("#cf8a4b", "#a8653d", "#70443b", "#ffedcf"),
    "penguin":   ("#647fa2", "#3e5878", "#25384f", "#f5f6f2"),
    "dino":      ("#8fbd72", "#679454", "#45664d", "#edfacf"),
}

OUTFITS = {
    "strawberry": ("#e84c61", "#b92e50", "#ff8b88", "#c9ef85", "#fff2d9"),
    "peach":      ("#ef9b83", "#c86662", "#ffd0a2", "#74ad76", "#fff4e7"),
    "rainbow":    ("#8bcbe3", "#5a91ca", "#f7c56a", "#f1789b", "#f3efff"),
    "starlight":  ("#62559d", "#383569", "#b7a8ec", "#f6d47a", "#eeebff"),
    "mushroom":   ("#c85157", "#943746", "#f18d78", "#f8e2af", "#fff3df"),
    "cookie":     ("#bf8757", "#87583f", "#eccb8e", "#f6e1b8", "#fff4dc"),
    "daisy":      ("#83b86d", "#58865a", "#e8ca65", "#fff1a2", "#f5f6db"),
    "heart":      ("#e9799c", "#b94d78", "#ffc5cf", "#f9e4d9", "#fff0f3"),
    "moon":       ("#697fb6", "#465b92", "#a5b7ee", "#f1d478", "#eff2ff"),
    "rainboots":  ("#e0b94d", "#a98735", "#7ac3cf", "#f5df8c", "#e9f6f6"),
}

TINTS = {
    "strawberry": "#fae8e4", "peach": "#fff0e5", "rainbow": "#e9f5f8",
    "starlight": "#eeebf8", "mushroom": "#f8ece1", "cookie": "#f4eee3",
    "daisy": "#f1f4df", "heart": "#fae8ee", "moon": "#e9edf8",
    "rainboots": "#eaf3f1",
}

EAR_SHAPES = {
    "cat": '<path d="M103 232 C83 204 80 148 93 103 Q97 89 110 104 L153 164Z"/><path d="M317 232 C337 204 340 148 327 103 Q323 89 310 104 L267 164Z"/>',
    "rabbit": '<path d="M130 182 C109 130 103 48 132 35 C158 24 167 107 167 178Z"/><path d="M290 182 C311 130 317 48 288 35 C262 24 253 107 253 178Z"/>',
    "panda": '<circle cx="111" cy="158" r="38"/><circle cx="309" cy="158" r="38"/>',
    "fox": '<path d="M104 211 Q78 155 91 83 Q94 67 109 83 L171 154Z"/><path d="M316 211 Q342 155 329 83 Q326 67 311 83 L249 154Z"/>',
    "lamb": '<path d="M113 235 Q75 208 83 171 Q86 148 111 151 Q110 112 143 122 Q166 85 198 116 Q221 83 246 116 Q281 92 299 134 Q337 126 334 165 Q359 193 326 226Z"/>',
    "otter": '<circle cx="112" cy="172" r="24"/><circle cx="308" cy="172" r="24"/>',
    "owl": '<path d="M108 196 Q73 151 101 110 Q112 98 127 117 L165 167Z"/><path d="M312 196 Q347 151 319 110 Q308 98 293 117 L255 167Z"/>',
    "guinea": '<ellipse cx="106" cy="174" rx="31" ry="27"/><ellipse cx="314" cy="174" rx="31" ry="27"/>',
    "seal": '',
    "dragon": '<path d="M117 173 Q81 138 105 93 Q114 78 127 105 L160 158Z"/><path d="M303 173 Q339 138 315 93 Q306 78 293 105 L260 158Z"/>',
    "corgi": '<path d="M102 225 Q76 175 93 88 Q98 66 114 83 L166 151Z"/><path d="M318 225 Q344 175 327 88 Q322 66 306 83 L254 151Z"/>',
    "hedgehog": '<path d="M92 215 L77 174 L111 185 L96 133 L137 160 L137 105 L173 148 L190 91 L213 144 L245 101 L247 157 L291 128 L277 181 L326 170 L306 220Z"/>',
    "alpaca": '<path d="M117 206 Q95 160 105 83 Q108 65 124 82 L165 155Z"/><path d="M303 206 Q325 160 315 83 Q312 65 296 82 L255 155Z"/>',
    "bear": '<circle cx="112" cy="158" r="35"/><circle cx="308" cy="158" r="35"/>',
    "lobster": '<path d="M154 154 C135 110 119 78 112 45 M266 154 C285 110 301 78 308 45" fill="none" stroke="#8f3c4d" stroke-width="12" stroke-linecap="round"/><circle cx="110" cy="42" r="13"/><circle cx="310" cy="42" r="13"/>',
    "unicorn": '<path d="M108 205 Q77 166 93 94 Q98 72 114 90 L169 157Z"/><path d="M312 205 Q343 166 327 94 Q322 72 306 90 L251 157Z"/><path d="M210 147 L192 54 Q210 63 228 54Z"/>',
    "frog": '<path d="M117 177 C93 143 91 97 119 87 Q149 81 158 130 L177 174Z"/><path d="M303 177 C327 143 329 97 301 87 Q271 81 262 130 L243 174Z"/><ellipse cx="120" cy="96" rx="23" ry="29"/><ellipse cx="300" cy="96" rx="23" ry="29"/>',
    "squirrel": '<circle cx="112" cy="160" r="28"/><circle cx="308" cy="160" r="28"/>',
    "penguin": '',
    "dino": '<path d="M104 208 L83 174 L117 179 L111 140 L145 157 L151 119 L182 150 L208 103 L231 151 L270 120 L266 165 L310 144 L296 193 L326 187 L306 226Z"/>',
}

TAILS = {
    "cat": '<path d="M270 425 C354 426 358 353 314 359 C285 363 292 397 316 394" fill="none" stroke="{fur}" stroke-width="28" stroke-linecap="round"/>',
    "rabbit": '<circle cx="297" cy="448" r="23"/>',
    "panda": '<circle cx="299" cy="444" r="21"/>',
    "fox": '<path d="M267 423 C352 405 366 463 326 484 Q300 492 284 465 Q316 471 323 448 Q304 439 281 456Z"/><path d="M301 457 Q327 474 348 458 Q342 482 318 482Z" fill="#fff3df"/>',
    "lamb": '<circle cx="297" cy="448" r="24"/>',
    "otter": '<path d="M270 427 C336 422 343 469 300 480" fill="none" stroke="{fur}" stroke-width="22" stroke-linecap="round"/>',
    "owl": '<path d="M263 425 Q305 434 299 474 L278 464Z"/>',
    "guinea": '<circle cx="296" cy="449" r="16"/>',
    "seal": '',
    "dragon": '<path d="M270 415 Q338 414 337 462 L373 470 L342 497 L325 478 Q302 488 279 463Z"/><path d="M325 432 L345 445 L325 449Z" fill="#f5d47a"/>',
    "corgi": '<path d="M274 425 Q318 411 324 447 Q307 458 285 447Z"/>',
    "hedgehog": '<path d="M273 424 Q331 418 345 466 L308 481 Q290 459 276 457Z"/>',
    "alpaca": '<path d="M270 428 Q318 425 311 470 Q289 480 276 456Z"/>',
    "bear": '<path d="M270 425 Q307 417 318 450 Q299 464 279 451Z"/>',
    "lobster": '<path d="M270 412 Q319 420 323 468 L296 491 L278 462Z"/>',
    "unicorn": '<path d="M270 426 Q324 416 327 460 Q307 476 279 454Z" fill="#d394c5"/>',
    "frog": '',
    "squirrel": '<path d="M276 414 C350 380 371 428 337 461 C366 459 359 496 323 488 C294 482 282 456 276 414Z"/><path d="M310 429 C343 412 350 438 329 455" fill="none" stroke="#f3c47d" stroke-width="13" stroke-linecap="round"/>',
    "penguin": '',
    "dino": '<path d="M270 421 Q335 416 354 455 L382 465 L350 486 L335 469 Q307 480 281 458Z"/>',
}

def svg_for(p):
    species = p["species"]
    outfit = p["outfit_key"]
    fur, fur_dark, fur_edge, belly = SPECIES[species]
    cloth, cloth_dark, cloth_light, accent, inner = OUTFITS[outfit]
    tint = TINTS[outfit]
    name = html.escape(p["name"])
    head = '<ellipse cx="210" cy="261" rx="119" ry="118"/>'
    if species == "lamb":
        head = '<path d="M111 327 Q78 310 84 276 Q65 248 91 227 Q81 192 116 180 Q126 145 163 158 Q187 126 213 157 Q244 130 265 163 Q305 146 315 184 Q351 197 329 233 Q356 263 331 290 Q334 319 304 330Z"/>'
    if species == "penguin":
        head = '<path d="M210 139 C278 139 330 193 329 264 C328 332 279 380 210 380 C141 380 92 332 91 264 C90 193 142 139 210 139Z"/>'
    ear_fill = fur
    ears = EAR_SHAPES[species].replace('fill="#fff"', 'fill="#fff"')
    tail = TAILS[species].format(fur=fur)
    outfit_icons = {
        "strawberry": '<path d="M192 404 Q210 385 228 404 Q227 432 210 440 Q193 432 192 404Z" fill="#e64b5d" stroke="#8c324a" stroke-width="3"/><path d="M207 399 Q201 386 193 390 Q197 401 207 404 M212 399 Q221 386 228 391 Q222 401 212 404" fill="#8bc66c"/><circle cx="201" cy="414" r="2.5" fill="#ffe9ae"/><circle cx="218" cy="421" r="2.5" fill="#ffe9ae"/>',
        "peach": '<circle cx="210" cy="414" r="22" fill="#ffbe9f" stroke="#a15c5a" stroke-width="3"/><path d="M210 392 Q207 414 211 435" stroke="#df8175" stroke-width="3"/><path d="M211 397 Q224 385 232 395 Q224 405 211 402" fill="#82b877"/>',
        "rainbow": '<path d="M161 389 Q210 362 259 389" fill="none" stroke="#f06d8c" stroke-width="9" stroke-linecap="round"/><path d="M169 397 Q210 376 251 397" fill="none" stroke="#f5be58" stroke-width="8" stroke-linecap="round"/><path d="M177 405 Q210 389 243 405" fill="none" stroke="#67bd8d" stroke-width="8" stroke-linecap="round"/><path d="M184 413 Q210 402 236 413" fill="none" stroke="#6ca8df" stroke-width="8" stroke-linecap="round"/>',
        "starlight": '<path d="M210 389 L216 405 L233 406 L220 417 L224 434 L210 425 L196 434 L200 417 L187 406 L204 405Z" fill="#ffe48b" stroke="#8d76bc" stroke-width="3"/><circle cx="178" cy="432" r="4" fill="#fff2ba"/><circle cx="243" cy="438" r="4" fill="#fff2ba"/>',
        "mushroom": '<path d="M181 414 Q210 393 239 414 L235 430 Q210 438 185 430Z" fill="#f4dfb9" stroke="#9a5a4b" stroke-width="3"/><circle cx="196" cy="418" r="3" fill="#c28b5c"/><circle cx="216" cy="425" r="3" fill="#c28b5c"/><circle cx="229" cy="414" r="3" fill="#c28b5c"/>',
        "cookie": '<circle cx="210" cy="414" r="23" fill="#dfb06c" stroke="#8e6247" stroke-width="3"/><circle cx="199" cy="406" r="3.5" fill="#805441"/><circle cx="218" cy="405" r="3.5" fill="#805441"/><circle cx="205" cy="421" r="3.5" fill="#805441"/><circle cx="220" cy="426" r="3" fill="#805441"/>',
        "daisy": '<circle cx="210" cy="414" r="8" fill="#f0bf4c"/>'+''.join(f'<ellipse cx="{210+18*__import__("math").cos(i*0.785):.1f}" cy="{414+18*__import__("math").sin(i*0.785):.1f}" rx="7" ry="11" transform="rotate({i*45} {210+18*__import__("math").cos(i*0.785):.1f} {414+18*__import__("math").sin(i*0.785):.1f})" fill="#fff5d3"/>' for i in range(8)),
        "heart": '<path d="M210 437 C202 427 184 416 190 402 C195 390 207 395 210 403 C214 394 228 391 233 403 C239 417 220 429 210 437Z" fill="#ef6687" stroke="#9e4263" stroke-width="3"/>',
        "moon": '<path d="M222 391 A25 25 0 1 0 232 430 A20 20 0 0 1 222 391Z" fill="#f7dc7d" stroke="#8f79af" stroke-width="3"/><circle cx="190" cy="428" r="3" fill="#fff2bd"/>',
        "rainboots": '<path d="M179 404 Q190 394 202 404 L198 427 Q189 434 177 427Z M218 404 Q230 394 241 404 L243 427 Q231 434 222 427Z" fill="#64b7c7" stroke="#477b8b" stroke-width="3"/><path d="M179 416 L198 416 M222 416 L241 416" stroke="#f8e287" stroke-width="5"/>',
    }[outfit]
    special = ""
    if species == "panda":
        special += '<ellipse cx="162" cy="265" rx="28" ry="36" fill="#34323b" opacity=".94"/><ellipse cx="258" cy="265" rx="28" ry="36" fill="#34323b" opacity=".94"/>'
    elif species == "fox":
        special += '<path d="M156 301 Q170 289 184 304 Q182 324 165 327 Q151 322 156 301Z M236 304 Q250 289 264 301 Q269 322 255 327 Q238 324 236 304Z" fill="#fff3df"/>'
    elif species == "owl":
        special += '<ellipse cx="161" cy="263" rx="37" ry="43" fill="#f7edda"/><ellipse cx="259" cy="263" rx="37" ry="43" fill="#f7edda"/><path d="M196 301 L210 320 L224 301Z" fill="#e6a94d"/>'
    elif species == "otter":
        special += '<ellipse cx="210" cy="309" rx="42" ry="26" fill="#f2d5b2"/><path d="M202 305 Q210 298 218 305 Q216 315 210 315 Q204 315 202 305Z" fill="#59423c"/>'
    elif species == "seal":
        special += '<ellipse cx="210" cy="310" rx="45" ry="27" fill="#edf5f3"/><path d="M203 306 Q210 300 217 306 Q215 315 210 315 Q205 315 203 306Z" fill="#526e78"/>'
    elif species == "penguin":
        special += '<ellipse cx="210" cy="309" rx="47" ry="33" fill="#f8f7ed"/><path d="M199 302 Q210 294 221 302 L210 320Z" fill="#f1bd55"/>'
    elif species == "frog":
        special += '<path d="M147 302 Q210 349 273 302" fill="none" stroke="#426b4b" stroke-width="7" stroke-linecap="round"/>'
    elif species == "hedgehog":
        special += '<path d="M98 210 Q81 173 110 139" fill="none" stroke="#f0c798" stroke-width="14" stroke-linecap="round"/>'
    if species not in ("owl", "frog", "lobster"):
        eyes = '<ellipse cx="166" cy="266" rx="11" ry="15" fill="#382d36"/><ellipse cx="254" cy="266" rx="11" ry="15" fill="#382d36"/><circle cx="170" cy="260" r="4.5" fill="#fff"/><circle cx="258" cy="260" r="4.5" fill="#fff"/>'
    elif species == "owl":
        eyes = '<ellipse cx="166" cy="265" rx="13" ry="17" fill="#302b35"/><ellipse cx="254" cy="265" rx="13" ry="17" fill="#302b35"/><circle cx="170" cy="259" r="5" fill="#fff"/><circle cx="258" cy="259" r="5" fill="#fff"/>'
    elif species == "frog":
        eyes = '<ellipse cx="166" cy="108" rx="12" ry="16" fill="#302b35"/><ellipse cx="254" cy="108" rx="12" ry="16" fill="#302b35"/><circle cx="170" cy="102" r="5" fill="#fff"/><circle cx="258" cy="102" r="5" fill="#fff"/>'
    else:
        eyes = '<ellipse cx="166" cy="266" rx="11" ry="15" fill="#382d36"/><ellipse cx="254" cy="266" rx="11" ry="15" fill="#382d36"/><circle cx="170" cy="260" r="4.5" fill="#fff"/><circle cx="258" cy="260" r="4.5" fill="#fff"/>'
    muzzle = ""
    if species not in ("fox", "owl", "frog", "penguin", "lobster"):
        muzzle = '<ellipse cx="210" cy="309" rx="29" ry="20" fill="'+belly+'"/>'
    if species not in ("owl", "frog", "lobster", "penguin"):
        muzzle += '<path d="M202 306 Q210 299 218 306 Q216 316 210 316 Q204 316 202 306Z" fill="#9d5b67"/><path d="M210 316 Q209 326 200 326 M210 316 Q211 326 220 326" fill="none" stroke="#76504f" stroke-width="3.5" stroke-linecap="round"/>'
    cheeks = '<ellipse cx="139" cy="304" rx="17" ry="9" fill="#f49ba1" opacity=".44"/><ellipse cx="281" cy="304" rx="17" ry="9" fill="#f49ba1" opacity=".44"/>'
    outfit_head = ""
    if outfit == "mushroom":
        outfit_head = '<path d="M91 201 Q111 137 210 138 Q309 137 329 201 Q319 223 299 217 Q285 229 270 216 Q252 229 235 216 Q214 230 195 216 Q177 229 160 216 Q141 228 124 216 Q103 224 91 201Z" fill="#cf5258" stroke="#8a3c4b" stroke-width="5"/><ellipse cx="156" cy="185" rx="12" ry="16" fill="#fff1dc"/><ellipse cx="208" cy="170" rx="15" ry="20" fill="#fff1dc"/><ellipse cx="265" cy="188" rx="11" ry="14" fill="#fff1dc"/>'
    elif outfit == "starlight":
        outfit_head = '<path d="M110 205 Q210 165 310 205" fill="none" stroke="#65589c" stroke-width="16" stroke-linecap="round"/><path d="M210 183 L216 195 L229 196 L219 205 L222 218 L210 211 L198 218 L201 205 L191 196 L204 195Z" fill="#f4d47b"/>'
    elif outfit == "daisy":
        outfit_head = '<circle cx="300" cy="205" r="9" fill="#e8c855"/><g fill="#fff4cf"><ellipse cx="300" cy="188" rx="7" ry="12"/><ellipse cx="300" cy="222" rx="7" ry="12"/><ellipse cx="283" cy="205" rx="12" ry="7"/><ellipse cx="317" cy="205" rx="12" ry="7"/></g>'
    clothes_extra = ""
    if outfit == "rainboots":
        clothes_extra += '<path d="M154 453 L184 453 M236 453 L266 453" stroke="#eafaff" stroke-width="7" stroke-linecap="round"/><path d="M177 374 L165 397 M244 370 L256 393" stroke="#f5e389" stroke-width="7" stroke-linecap="round"/>'
    if outfit == "daisy":
        clothes_extra += '<path d="M153 459 Q210 478 267 459" fill="none" stroke="#fff0a0" stroke-width="7" stroke-linecap="round"/><circle cx="158" cy="461" r="8" fill="#fff4d2"/><circle cx="262" cy="461" r="8" fill="#fff4d2"/>'
    if outfit == "rainbow":
        clothes_extra += '<path d="M153 454 Q210 468 267 454" fill="none" stroke="#f7d36f" stroke-width="7"/><path d="M158 465 Q210 479 262 465" fill="none" stroke="#f082a0" stroke-width="7"/>'
    body_fill = "#273e58" if species == "penguin" else "url(#fur)"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="620" viewBox="0 0 420 620">
<title>{name}</title>
<defs>
 <radialGradient id="fur" cx="34%" cy="24%" r="82%"><stop offset="0" stop-color="{fur}"/><stop offset=".72" stop-color="{fur_dark}"/><stop offset="1" stop-color="{fur_edge}"/></radialGradient>
 <linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{cloth_light}"/><stop offset=".56" stop-color="{cloth}"/><stop offset="1" stop-color="{cloth_dark}"/></linearGradient>
 <linearGradient id="base" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff8e9"/><stop offset=".45" stop-color="#d7c9b3"/><stop offset="1" stop-color="#9c8978"/></linearGradient>
 <radialGradient id="halo"><stop stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="{tint}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="420" height="620" rx="38" fill="{tint}"/>
<circle cx="210" cy="286" r="187" fill="url(#halo)" opacity=".5"/>
<ellipse cx="210" cy="568" rx="116" ry="18" fill="#625346" opacity=".2"/>
{tail}
<g fill="url(#fur)" stroke="{fur_edge}" stroke-width="5" stroke-linejoin="round">{ears}</g>
<g fill="{fur}" stroke="{fur_edge}" stroke-width="4" stroke-linejoin="round">
 <path d="M151 376 Q121 380 119 415 Q118 445 146 458 L170 439 L166 392Z"/>
 <path d="M269 376 Q299 380 301 415 Q302 445 274 458 L250 439 L254 392Z"/>
</g>
<g fill="url(#cloth)" stroke="{cloth_dark}" stroke-width="5" stroke-linejoin="round">
 <path d="M154 357 Q210 328 266 357 Q291 377 287 449 L279 484 Q274 501 255 502 L165 502 Q146 501 141 484 L133 449 Q129 377 154 357Z"/>
 <path d="M151 376 Q128 384 130 421 Q132 445 150 451 L166 429 L166 389Z"/>
 <path d="M269 376 Q292 384 290 421 Q288 445 270 451 L254 429 L254 389Z"/>
</g>
<path d="M157 365 Q210 387 263 365" fill="none" stroke="{accent}" stroke-width="12" stroke-linecap="round"/>
<path d="M153 472 Q210 491 267 472" fill="none" stroke="{cloth_light}" stroke-width="5" opacity=".8"/>
{clothes_extra}{outfit_icons}
<g fill="url(#fur)" stroke="{fur_edge}" stroke-width="4">
 <path d="M164 489 Q160 519 163 539 Q166 550 192 548 Q205 547 205 537 L203 492Z"/>
 <path d="M217 492 L215 537 Q215 548 229 549 Q255 551 258 539 L256 489Z"/>
</g>
<g fill="{accent}" stroke="{cloth_dark}" stroke-width="4">
 <path d="M153 523 Q177 516 203 526 L204 545 Q202 556 168 556 Q147 555 147 545Z"/>
 <path d="M217 526 Q243 516 267 523 L273 545 Q273 555 252 556 Q218 556 216 545Z"/>
</g>
<path d="M152 544 Q178 550 202 543 M218 543 Q244 550 270 544" fill="none" stroke="#fff5d4" stroke-width="4" opacity=".8"/>
<path d="M151 551 Q178 560 204 550 Q210 564 210 570 Q166 576 129 563 Q136 552 151 551Z" fill="url(#base)" stroke="#968270" stroke-width="4"/>
<path d="M216 550 Q242 560 269 551 Q284 552 291 563 Q254 576 210 570 Q210 564 216 550Z" fill="url(#base)" stroke="#968270" stroke-width="4"/>
<ellipse cx="210" cy="563" rx="82" ry="11" fill="none" stroke="#fff9ed" stroke-width="4" opacity=".9"/>
<ellipse cx="210" cy="581" rx="98" ry="19" fill="url(#base)" stroke="#988674" stroke-width="4"/>
<ellipse cx="210" cy="577" rx="85" ry="10" fill="none" stroke="#fff9ec" stroke-width="4" opacity=".9"/>
<ellipse cx="210" cy="579" rx="65" ry="5" fill="#8a7868" opacity=".28"/>
<g fill="{body_fill}" stroke="{fur_edge}" stroke-width="5">
 {head}
</g>
{special}{muzzle}
{eyes}{cheeks}
<path d="M122 213 Q139 179 168 169" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".45"/>
<ellipse cx="129" cy="240" rx="8" ry="14" fill="#fff" opacity=".25"/>
{outfit_head}
<path d="M167 384 Q151 401 153 424" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".28"/>
<circle cx="278" cy="535" r="5" fill="#f8e6b1" opacity=".9"/>
</svg>'''


if __name__ == "__main__":
    species = sys.argv[1]
    products = [p for p in DEFAULT_PRODUCTS if p["species"] == species]
    if not products:
        raise SystemExit(f"unknown species: {species}")
    result = [dict(p, svg=svg_for(p)) for p in products]
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
