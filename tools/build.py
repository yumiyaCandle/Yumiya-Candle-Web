#!/usr/bin/env python3
"""Fabrique la page en un seul fichier (toutes les images intégrées), pour l'ouvrir sans serveur.
   python3 tools/build.py [sortie.html]   (par défaut : Yumiya-Candle.html, à côté du site)"""
import base64, glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
uri = lambda p: 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(R, p), 'rb').read()).decode()
s = open(os.path.join(R, 'index.html'), encoding='utf8').read()
M = {'img/' + os.path.basename(p): uri('img/' + os.path.basename(p)) for p in sorted(glob.glob(R + '/img/*.webp'))}
film = [uri('img/film/f%03d.webp' % i) for i in range(120)]
# remplace à la volée chaque « img/… » ajouté dans la page par l'image intégrée
JS = r'''(function(){var M=window.__IMG;
function sw(t){return t.replace(/(["'(]?)(img\/[\w-]+\.webp)/g,function(a,q,p){return M[p]?q+M[p]:a})}
function fix(n){if(n.nodeType!==1)return;["src","href"].forEach(function(k){if(k==="href"&&n.tagName!=="LINK")return;var v=n.getAttribute(k);if(v&&M[v])n.setAttribute(k,M[v])});
var st=n.getAttribute("style");if(st&&st.indexOf("img/")>-1)n.setAttribute("style",sw(st));
if(n.querySelectorAll)n.querySelectorAll('img[src^="img/"],link[href^="img/"],[style*="img/"]').forEach(fix)}
new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==="attributes")fix(m.target);else m.addedNodes.forEach(fix)})}).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["src","style","href"]});
window.__img=function(p){return M[p]||p};})();'''
head = '<script>window.__img=function(p){return p};</script>'
assert s.count(head) == 1
s = s.replace(head, '<script>window.__IMG=' + json.dumps(M) + ';\n' + JS + '\nwindow.FILM_SRC=' + json.dumps(film) + ';</script>')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(R), 'Yumiya-Candle.html')
open(out, 'w', encoding='utf8').write(s); print(out, len(s) // 1024, 'Ko')
