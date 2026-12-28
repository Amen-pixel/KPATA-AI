import { Image, ImageSourcePropType, Text, View, ViewStyle } from 'react-native';
import { contenu } from './annonce';
import type { Brief } from './carnet';
import { C, ETIQUETTES, F } from './theme';

export type Style = 'pagne' | 'marche' | 'vitrine' | 'soleil' | 'fete' | 'nuit';
export type Format = 'carre' | 'portrait' | 'statut';
export const STYLES: [Style, string][] = [['pagne', 'Pagne'], ['marche', 'Marché'], ['vitrine', 'Vitrine'], ['soleil', 'Soleil'], ['fete', 'Fête'], ['nuit', 'Nuit']];
export const HAUTEURS: Record<Format, number> = { carre: 360, portrait: 450, statut: 640 };
const L = 360;
const FOND = { pagne: require('../assets/motifs/pagne.png'), fete: require('../assets/motifs/fete.png'), soleil: require('../assets/motifs/soleil.png') };
const ROSACE = require('../assets/motifs/rosace.png'), SANDALES = require('../assets/motifs/sandales.png');

/** La plus grande taille où le texte tient. 0,53 = largeur moyenne d'une lettre, un peu large pour rester sûr. */
export function taille(t: string, largeur: number, max: number, lignes: number, lettre = 0.53) {
  const mot = Math.max(...t.split(/\s+/).map((x) => x.length));
  for (let s = max; s > 11; s--) {
    if (mot * s * lettre > largeur) continue;
    let n = 1, ici = 0;
    for (const m of t.split(/\s+/)) { const w = (m.length + 0.4) * s * lettre; if (ici && ici + w > largeur) { n++; ici = w; } else ici += w; }
    if (n <= lignes) return s;
  }
  return 11;
}
/** Le motif garde sa taille quel que soit le format : on en montre plus ou moins. */
const Fond = ({ n, style, children }: { n: keyof typeof FOND; style: ViewStyle; children: React.ReactNode }) => (
  <View style={[{ overflow: 'hidden' }, style]}><Image fadeDuration={0} source={FOND[n]} resizeMode="stretch" style={{ position: 'absolute', left: 0, top: 0, width: 360, height: 640 }} />{children}</View>
);
type PT = { t: string; l: number; max: number; n?: number; c: string; centre?: boolean; droite?: boolean; police?: string; e?: number };
const T = ({ t, l, max, n = 1, c, centre, droite, police = F.serre, e = 0.98 }: PT) => {
  const s = taille(t, l, max, n, police === F.serre ? 0.53 : 0.57);
  return <Text allowFontScaling={false} style={{ fontFamily: police, fontSize: s, lineHeight: Math.round(s * (police === F.serre ? e : 1.22)), color: c, letterSpacing: police === F.serre ? -s * 0.012 : 0, textAlign: centre ? 'center' : droite ? 'right' : 'left', includeFontPadding: false }}>{t}</Text>;
};

/** L'affiche, dessinée à 360 de large puis mise à l'échelle : la même à l'écran et dans le fichier. */
export function Affiche({ brief, style, format = 'portrait', photo, exemple, largeur, pret }: { brief: Brief; style: Style; format?: Format; photo?: string; exemple?: boolean; largeur: number; pret?: () => void }) {
  const H = HAUTEURS[format], z = largeur / L, k = contenu(brief), carre = format === 'carre', haut = format === 'statut';
  const etiq = ETIQUETTES[brief.intent ?? ''] ?? '';
  const source: ImageSourcePropType = photo ? { uri: photo } : exemple ? SANDALES : ROSACE;

  /** La photo du commerçant remplit la forme ; un dessin garde ses bords. */
  const Visuel = ({ t, h = t, r = t / 2, fond }: { t: number; h?: number; r?: number; fond?: string }) => (
    <View style={{ width: t, height: h, borderRadius: r, overflow: 'hidden', backgroundColor: photo ? C.sable : fond, alignItems: 'center', justifyContent: 'center' }}>
      <Image fadeDuration={0} source={source} onLoad={pret} resizeMode={photo ? 'cover' : 'contain'} style={photo ? { width: t, height: h } : { width: Math.min(t, h) * (exemple ? 0.92 : 0.86), height: Math.min(t, h) * (exemple ? 0.92 : 0.86) }} />
    </View>
  );
  const Infos = ({ c, l, centre }: { c: string; l: number; centre?: boolean }) => (
    <View style={{ width: l, gap: 1 }}>
      {k.second ? <T t={k.second} l={l} max={14} n={2} c={c} police={F.fort} centre={centre} /> : null}
      {k.quand ? <T t={k.quand} l={l} max={13} n={2} c={c} police={F.moyen} centre={centre} /> : null}
      {k.lieu ? <T t={k.lieu} l={l} max={13} n={2} c={c} police={F.moyen} centre={centre} /> : null}
    </View>
  );
  const Tel = ({ c, l, centre }: { c: string; l: number; centre?: boolean }) => (k.tel ? <View style={{ width: l }}><T t={k.tel} l={l} max={21} c={c} police={F.fort} centre={centre} droite={!centre} /></View> : null);
  const Pied = ({ fond, c }: { fond: string; c: string }) => (
    <View style={{ backgroundColor: fond, paddingHorizontal: 22, paddingTop: 13, paddingBottom: haut ? 34 : 15, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}><Infos c={c} l={148} /><Tel c={c} l={158} /></View>
  );
  const Entete = ({ c, centre }: { c: string; centre?: boolean }) => <T t={k.nom ? `${etiq}, ${k.nom}` : etiq} l={300} max={13.5} c={c} police={F.fort} centre={centre} />;
  const cote = (H - 360) * 0.42; // la place gagnée sur les formats plus hauts

  const dessins: Record<Style, () => React.ReactNode> = {
    pagne: () => (
      <View style={{ flex: 1, backgroundColor: C.nuit }}>
        <Fond n="pagne" style={{ flex: 1, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
          <View style={{ width: 200 + cote * 0.95, height: 200 + cote * 0.95, borderRadius: 300, backgroundColor: C.or, alignItems: 'center', justifyContent: 'center', maxWidth: 312, maxHeight: 312 }}><Visuel t={Math.min(284, 178 + cote * 0.9)} /></View>
        </Fond>
        <View style={{ paddingHorizontal: 22, paddingTop: 13, paddingBottom: haut ? 36 : 16, gap: 4 }}>
          <Entete c={C.lait} />
          <T t={k.titre} l={316} max={36} n={2} c={C.creme} />
          {k.fort ? <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 10 }}><T t={k.fort} l={200} max={32} c={C.or} />{k.autre ? <T t={k.autre} l={110} max={17} c={C.creme} police={F.fort} /> : null}</View> : null}
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-end', marginTop: 4 }}><Infos c={C.creme} l={150} /><Tel c={C.creme} l={158} /></View>
        </View>
      </View>
    ),
    marche: () => (
      <View style={{ flex: 1, backgroundColor: C.or }}>
        <View style={{ paddingHorizontal: 22, paddingTop: haut ? 44 : 18, gap: 3 }}><Entete c={C.nuit} /><T t={k.titre} l={316} max={carre ? 42 : 58} n={2} c={C.nuit} e={0.9} /></View>
        <View style={{ flex: 1, alignItems: 'flex-end', justifyContent: 'center', paddingRight: 22 }}>
          <View style={{ transform: [{ rotate: '4deg' }] }}><Visuel t={Math.min(250, 160 + cote)} h={Math.min(270, 158 + cote)} r={photo ? 26 : 0} /></View>
          {k.fort ? <View style={{ position: 'absolute', left: 20, width: 122, height: 122, borderRadius: 61, backgroundColor: C.terre, alignItems: 'center', justifyContent: 'center', transform: [{ rotate: '-9deg' }] }}><T t={k.fort} l={96} max={33} n={2} c={C.creme} centre />{k.autre ? <T t={k.autre} l={90} max={14} c={C.creme} police={F.fort} centre /> : null}</View> : null}
        </View>
        <Pied fond={C.nuit} c={C.creme} />
      </View>
    ),
    vitrine: () => (
      <View style={{ flex: 1, backgroundColor: C.sable, padding: 20, paddingVertical: haut ? 40 : 20, gap: 12 }}>
        <View style={{ flex: 1, borderRadius: 18, overflow: 'hidden', backgroundColor: '#E3D6BF', alignItems: 'center', justifyContent: 'center' }}>{photo ? <Image fadeDuration={0} source={source} onLoad={pret} resizeMode="cover" style={{ width: '100%', height: '100%' }} /> : <Visuel t={Math.min(280, 170 + cote)} r={0} />}</View>
        <View style={{ gap: 2 }}><Entete c={C.doux} /><T t={k.titre} l={318} max={34} n={2} c={C.nuit} />{k.fort ? <T t={k.autre ? `${k.fort}   ${k.autre}` : k.fort} l={318} max={27} c={C.brique} /> : null}</View>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-end' }}><Infos c={C.nuit} l={152} /><Tel c={C.nuit} l={160} /></View>
      </View>
    ),
    soleil: () => (
      <View style={{ flex: 1, backgroundColor: C.terre }}>
        <Fond n="soleil" style={{ flex: 1, alignItems: 'center', justifyContent: 'space-evenly', paddingTop: haut ? 34 : 12, paddingBottom: 12, overflow: 'hidden' }}>
          <View style={{ backgroundColor: C.creme, borderRadius: 14, paddingHorizontal: 16, paddingVertical: 8, maxWidth: 330 }}><Entete c={C.brique} centre /><T t={k.titre} l={290} max={carre ? 32 : 40} n={2} c={C.nuit} centre /></View>
          <View style={{ alignItems: 'center' }}><View style={{ borderRadius: 200, backgroundColor: C.creme, padding: 9 }}><Visuel t={Math.min(270, 128 + cote * 1.5)} /></View>
            {k.fort ? <View style={{ marginTop: -24, backgroundColor: C.nuit, borderRadius: 40, paddingHorizontal: 22, paddingVertical: 7, alignItems: 'center' }}><T t={k.fort} l={200} max={31} c={C.or} centre />{k.autre ? <T t={k.autre} l={150} max={13} c={C.creme} police={F.fort} centre /> : null}</View> : null}</View>
        </Fond>
        <Pied fond={C.nuit} c={C.creme} />
      </View>
    ),
    fete: () => (
      <Fond n="fete" style={{ flex: 1, padding: 26, paddingVertical: haut ? 44 : 24 }}>
        <View style={{ flex: 1, backgroundColor: C.creme, borderRadius: carre ? 60 : 154, padding: 7 }}>
          <View style={{ flex: 1, borderWidth: 2.5, borderColor: C.or, borderRadius: carre ? 54 : 147, alignItems: 'center', justifyContent: 'center', gap: haut ? 9 : carre ? 1 : 4 }}>
            <Visuel t={carre ? 72 : Math.min(210, 92 + cote * 1.05)} />
            <T t={etiq} l={200} max={13} c={C.doux} police={F.fort} centre />
            <T t={k.titre} l={256} max={35} n={2} c={C.vert} centre />
            {k.fort ? <T t={k.fort} l={230} max={35} c={C.brique} centre /> : null}
            {k.autre ? <T t={k.autre} l={200} max={16} c={C.nuit} police={F.fort} centre /> : null}
            <Infos c={C.nuit} l={238} centre />
            <Tel c={C.nuit} l={214} centre />
            {k.nom ? <T t={k.nom} l={190} max={13} c={C.doux} police={F.fort} centre /> : null}
          </View>
        </View>
      </Fond>
    ),
    nuit: () => (
      <View style={{ flex: 1, backgroundColor: C.prune, overflow: 'hidden', padding: 22, paddingVertical: haut ? 44 : 20 }}>
        <View style={{ position: 'absolute', left: 118, top: -40, width: 350, height: 350, borderRadius: 175, backgroundColor: '#7A2A66' }} />
        <Entete c={C.or} />
        <View style={{ marginTop: 4 }}><T t={k.titre} l={310} max={carre ? 40 : 54} n={2} c={C.creme} e={0.9} /></View>
        <View style={{ flex: 1, alignItems: 'flex-end', justifyContent: 'center' }}>
          <Visuel t={Math.min(250, 150 + cote)} />
          {k.fort ? <View style={{ position: 'absolute', left: 0, bottom: 14, backgroundColor: C.or, borderRadius: 14, paddingHorizontal: 15, paddingVertical: 11, transform: [{ rotate: '-5deg' }] }}><T t={k.fort} l={130} max={36} n={2} c={C.nuit} />{k.autre ? <T t={k.autre} l={130} max={15} c={C.nuit} police={F.fort} /> : null}</View> : null}
        </View>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-end', marginTop: 8 }}><Infos c={C.creme} l={150} /><Tel c={C.creme} l={160} /></View>
      </View>
    ),
  };
  return (
    <View style={{ width: largeur, height: H * z, overflow: 'hidden' }} accessible accessibilityRole="image" accessibilityLabel={`Affiche : ${[k.titre, k.fort, k.quand, k.lieu, k.tel].filter(Boolean).join(', ')}`}>
      <View style={{ width: L, height: H, transform: [{ scale: z }], transformOrigin: 'top left' }}>{dessins[style]()}</View>
    </View>
  );
}
