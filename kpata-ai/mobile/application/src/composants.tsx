import { ReactNode, useEffect, useRef, useState } from 'react';
import { AccessibilityInfo, Animated, Dimensions, Easing, Image, Pressable, ScrollView, StyleSheet, Text, TextInput, TextInputProps, View, ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Circle, Path, Rect } from 'react-native-svg';
import { C, EXEMPLES, F, INTENTIONS, NOMS } from './theme';

/* --- marque --- */
export const Oiseau = ({ taille = 42, corps = C.nuit, aile = C.blanc }) => (
  <Svg width={taille} height={taille} viewBox="-54 -56 108 102" aria-hidden>
    <Path fill={corps} d="M-49 -33C-20 -39 5 -24 11 3C-17 8 -42 -6 -49 -33Z" />
    <Path fill={aile} d="M-9 -52C19 -45 34 -23 24 3C20.49 .86 17.21 -1.55 14.18 -4.23Q9.17 -19.26 -3.04 -28.46C-5.97 -35.43 -7.99 -43.26 -9 -52Z" />
    <Path fill={corps} d="M-32 38C-21 20 -2 12 16 14C22 4 35 0 48 7C41 10 38 14 36 21C28 42 -4 51 -32 38Z" />
  </Svg>
);

const TRAITS: Record<string, string> = {
  retour: 'M15 5l-7 7 7 7', suite: 'M9 5l7 7-7 7', croix: 'M6 6l12 12M18 6L6 18', crayon: 'M4 20l1-4.5L16 4.5a2.1 2.1 0 0 1 3 3L8.5 19z',
  partage: 'M12 15V3.5M7.5 7.5L12 3l4.5 4.5M5 12.5V20h14v-7.5', bas: 'M12 4v11M7.5 11L12 15.500 16.500 11M5 20h14', ok: 'M5 12.500l4.500 4.500L19 7.500',
  accueil: 'M4 11l8-7 8 7v9h-5.500v-6h-5v6H4z', images: 'M6 6.500h8a2.500 2.500 0 0 1 2.500 2.500v9a2.500 2.500 0 0 1-2.500 2.500H6A2.500 2.500 0 0 1 3.500 18V9A2.500 2.500 0 0 1 6 6.500zM8 3.500h10A2.500 2.500 0 0 1 20.500 6v11',
  idee: 'M9 18h6M10 21h4M12 3a6.500 6.500 0 0 0-4 11.600c.7.6 1 1.400 1 2.400h6c0-1 .3-1.800 1-2.400A6.500 6.500 0 0 0 12 3z',
  commerce: 'M4 10v10h16V10M3 9l2-5h14l2 5a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM10 20v-5h4v5',
  son: 'M4 9.500v5h3.500L12 18V6L7.500 9.500zM15.500 9a4 4 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11',
  relance: 'M19.500 12a7.500 7.500 0 1 1-2.300-5.400M19.500 3.500v4h-4', bulle: 'M4 19.500l1.300-3.900A8 8 0 1 1 8.600 18.500z', poubelle: 'M4.500 7h15M9 7V4h6v3M6.500 7l1 13h9l1-13',
  efface: 'M9 6h11v12H9l-6-6zM12 9.500l5 5M17 9.500l-5 5', galerie: 'M6 4h12a3 3 0 0 1 3 3v10a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3zM4 17l5-5 4 4 2.500-2.500L20 18',
  copie: 'M9 8.500h10v12H9zM5 16V3.500h10', reglage: 'M4 7h9M17 7h3M4 17h3M11 17h9',
};
export function Icone({ nom, couleur = C.nuit, taille = 24 }: { nom: string; couleur?: string; taille?: number }) {
  const t = { stroke: couleur, strokeWidth: 2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, fill: 'none' };
  return (
    <Svg width={taille} height={taille} viewBox="0 0 24 24" aria-hidden>
      {nom === 'micro' && <><Rect {...t} x="8.5" y="2.5" width="7" height="12" rx="3.5" /><Path {...t} d="M5 11.5a7 7 0 0 0 14 0M12 18.5V22" /></>}
      {nom === 'photo' && <><Path {...t} d="M3 8.5A2 2 0 0 1 5 6.5h2.5L9 4h6l1.500 2.500H19a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /><Circle {...t} cx="12" cy="12.500" r="3.600" /></>}
      {nom === 'lecture' && <Path fill={couleur} d="M8 5.5v13l11-6.5z" />}
      {nom === 'pause' && <><Rect x="7" y="5" width="3.5" height="14" rx="1" fill={couleur} /><Rect x="13.500" y="5" width="3.5" height="14" rx="1" fill={couleur} /></>}
      {nom === 'arret' && <Rect x="6.500" y="6.500" width="11" height="11" rx="2.500" fill={couleur} />}
      {nom === 'reglage' && <><Circle {...t} cx="15" cy="7" r="2" /><Circle {...t} cx="9" cy="17" r="2" /></>}
      {TRAITS[nom] ? <Path {...t} d={TRAITS[nom]} /> : null}
    </Svg>
  );
}

/** Une pièce du pagne : triangle, losange, arche, cible ou rayures. */
export const TONS: [string, string, string][] = [[C.terre, C.or, C.creme], [C.vert, C.or, C.creme], [C.or, C.terre, C.nuit], [C.creme, C.vert, C.terre], [C.terre, C.creme, C.or], [C.or, C.nuit, C.terre], [C.prune, C.or, C.creme], [C.vert, C.creme, C.or], [C.or, C.vert, C.creme]];
export function Motif({ n, tons, taille, rayon = 0 }: { n: number; tons: [string, string, string]; taille: number; rayon?: number }) {
  const [f, e, a] = tons;
  return (
    <View style={{ width: taille, height: taille, borderRadius: rayon, overflow: 'hidden', backgroundColor: f }} aria-hidden>
      <Svg width={taille} height={taille} viewBox="0 0 60 60">
        {n === 0 && <><Path d="M0 60L30 0L60 60z" fill={e} /><Path d="M16.500 60L30 31L43.500 60z" fill={a} /></>}
        {n === 1 && <><Path d="M30 0L60 30L30 60L0 30z" fill={e} /><Circle cx="30" cy="30" r="8" fill={a} /></>}
        {n === 2 && <><Path d="M0 60A30 60 0 0 1 60 60z" fill={e} /><Path d="M16 60A14 30 0 0 1 44 60z" fill={a} /></>}
        {n === 3 && <><Circle cx="30" cy="30" r="25" fill={e} /><Circle cx="30" cy="30" r="15" fill={f} /><Circle cx="30" cy="30" r="6.500" fill={a} /></>}
        {n === 4 && <><Rect y="7" width="60" height="9" fill={e} /><Rect y="25" width="60" height="9" fill={a} /><Rect y="43" width="60" height="9" fill={e} /></>}
      </Svg>
    </View>
  );
}
/** Vrai si le téléphone demande moins d'animations. */
export function useCalme() {
  const [calme, setCalme] = useState(false);
  useEffect(() => {
    AccessibilityInfo.isReduceMotionEnabled().then(setCalme);
    const e = AccessibilityInfo.addEventListener('reduceMotionChanged', setCalme);
    return () => e.remove();
  }, []);
  return calme;
}

/* --- textes --- */
const GRAND = Dimensions.get('window').width < 380 ? 29 : 34;
/** En français, « ? » et « ! » ne passent jamais seuls à la ligne. */
const propre = (x: ReactNode) => (typeof x === 'string' ? x.replace(/ ([?!:»])/g, '\u00a0$1').replace(/« /g, '«\u00a0') : x);
export const Titre = ({ children, couleur = C.nuit, petit, centre, t }: { children: ReactNode; couleur?: string; petit?: boolean; centre?: boolean; t?: number }) => (
  <Text accessibilityRole="header" maxFontSizeMultiplier={1.2} style={[{ fontFamily: F.fort, fontSize: petit ? 28 : GRAND, lineHeight: petit ? 31 : GRAND * 1.09, letterSpacing: -0.8, color: couleur, textAlign: centre ? 'center' : 'left' }, t ? { fontSize: t, lineHeight: t * 1.07 } : null]}>{propre(children)}</Text>
);
export const Texte = ({ children, couleur = C.nuit, fort, petit, centre, style, lignes }: { children: ReactNode; couleur?: string; lignes?: number; fort?: boolean; petit?: boolean; centre?: boolean; style?: any }) => (
  <Text numberOfLines={lignes} maxFontSizeMultiplier={1.4} style={[{ fontFamily: fort ? F.fort : F.moyen, fontSize: petit ? 15 : 17, lineHeight: petit ? 21 : 24, color: couleur, textAlign: centre ? 'center' : 'left' }, style]}>{propre(children)}</Text>
);

/* --- gestes --- */
type Ton = 'nuit' | 'or' | 'clair' | 'sable' | 'brun' | 'miel';
export function Bouton({ titre, onPress, ton = 'nuit', icone, style }: { titre: string; onPress: () => void; ton?: Ton; icone?: string; style?: ViewStyle }) {
  const fond = { nuit: C.nuit, or: C.or, clair: C.blanc, sable: C.sable, brun: C.brun, miel: '#FFD466' }[ton];
  const encre = ton === 'nuit' || ton === 'brun' ? C.creme : C.nuit;
  return (
    <Pressable accessibilityRole="button" onPress={onPress} android_ripple={{ color: ton === 'nuit' || ton === 'brun' ? '#ffffff30' : '#211A1020' }}
      style={({ pressed }) => [s.bouton, { backgroundColor: fond, opacity: pressed ? 0.88 : 1 }, style]}>
      {icone ? <Icone nom={icone} couleur={encre} /> : null}
      <Text maxFontSizeMultiplier={1.25} style={{ fontFamily: F.fort, fontSize: 18, color: encre }}>{titre}</Text>
    </Pressable>
  );
}
export const Lien = ({ titre, onPress }: { titre: string; onPress: () => void }) => (
  <Pressable accessibilityRole="button" onPress={onPress} hitSlop={6} style={{ minHeight: 44, justifyContent: 'center' }}>
    <Texte fort style={{ textDecorationLine: 'underline' }}>{titre}</Texte>
  </Pressable>
);
export const Rond = ({ icone, nom, onPress, couleur = C.nuit, fond = C.sable, t = 48 }: { icone: string; nom: string; onPress: () => void; couleur?: string; fond?: string; t?: number }) => (
  <Pressable accessibilityRole="button" accessibilityLabel={nom} onPress={onPress} hitSlop={4} style={({ pressed }) => ({ width: t, height: t, borderRadius: t / 2, backgroundColor: fond, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.8 : 1 })}><Icone nom={icone} couleur={couleur} taille={t * 0.48} /></Pressable>
);
export const Etapes = ({ n, sur = 4 }: { n: number; sur?: number }) => (
  <View style={{ flexDirection: 'row', gap: 6 }} accessible accessibilityLabel={`Étape ${n} sur ${sur}`}>
    {Array.from({ length: sur }, (_, i) => <View key={i} style={{ width: i + 1 === n ? 26 : 9, height: 9, borderRadius: 5, backgroundColor: i + 1 === n ? C.terre : '#DCD2BF' }} />)}
  </View>
);
/** En-tête : un bouton à gauche, un repère au centre, un bouton à droite. */
export const Tete = ({ gauche, centre, droite }: { gauche?: ReactNode; centre?: ReactNode; droite?: ReactNode }) => (
  <View style={{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>{gauche ?? <View style={{ width: 48 }} />}{centre}{droite ?? <View style={{ width: 48 }} />}</View>
);
export const Puce = ({ titre, choisie, onPress }: { titre: string; choisie: boolean; onPress: () => void }) => (
  <Pressable accessibilityRole="radio" accessibilityState={{ checked: choisie }} onPress={onPress} hitSlop={3} style={{ minHeight: 44, justifyContent: 'center', paddingHorizontal: 17, borderRadius: 22, backgroundColor: choisie ? C.nuit : C.sable }}><Texte fort petit couleur={choisie ? C.creme : C.nuit} style={{ fontSize: 16 }}>{titre}</Texte></Pressable>
);
export const Bascule = ({ on }: { on: boolean }) => (
  <View style={{ width: 58, height: 34, borderRadius: 17, padding: 4, backgroundColor: on ? '#C4461A' : '#6B6152', alignItems: on ? 'flex-end' : 'flex-start' }}><View style={{ width: 26, height: 26, borderRadius: 13, backgroundColor: C.blanc }} /></View>
);

/* --- pages --- */
export function Page({ fond, children, tete, bas, defile = true, sansBas }: { fond: string; children: ReactNode; tete?: ReactNode; bas?: ReactNode; defile?: boolean; sansBas?: boolean }) {
  const b = useSafeAreaInsets();
  const corps = <View style={[s.corps, !defile && { flex: 1 }]}>{children}</View>;
  return (
    <View style={{ flex: 1, backgroundColor: fond, paddingTop: b.top + 10, paddingBottom: sansBas ? 0 : b.bottom + 18 }}>
      {tete ? <View style={s.tete}>{tete}</View> : null}
      {defile ? <ScrollView keyboardShouldPersistTaps="handled" showsVerticalScrollIndicator={false} contentContainerStyle={{ flexGrow: 1 }}>{corps}</ScrollView> : corps}
      {bas ? <View style={s.bas}>{bas}</View> : null}
    </View>
  );
}
export const Marque = ({ children }: { children?: ReactNode }) => (
  <><Oiseau /><Texte fort style={{ fontSize: 22, flex: 1 }}>Kpata AI</Texte>{children}</>
);

/** Des pièces de pagne qui se posent une à une pendant l'attente. */
export function Assemblage({ largeur = 272 }: { largeur?: number }) {
  const calme = useCalme(), t = largeur / 4;
  const v = useRef(Array.from({ length: 20 }, () => new Animated.Value(0))).current;
  useEffect(() => {
    if (calme) return v.forEach((x) => x.setValue(1));
    const vers = (toValue: number) => Animated.stagger(70, v.map((x) => Animated.timing(x, { toValue, duration: 520, easing: Easing.out(Easing.back(1.4)), useNativeDriver: true })));
    const boucle = Animated.loop(Animated.sequence([vers(1), Animated.delay(500), vers(0)]));
    boucle.start();
    return () => boucle.stop();
  }, [calme, v]);
  return (
    <View style={{ width: largeur, height: t * 5, flexDirection: 'row', flexWrap: 'wrap', borderRadius: 26, overflow: 'hidden' }} aria-hidden>
      {v.map((x, k) => {
        const i = k % 4, j = Math.floor(k / 4);
        return (
          <Animated.View key={k} style={{ width: t, height: t, opacity: x.interpolate({ inputRange: [0, 0.6, 1], outputRange: [0.12, 1, 1] }), transform: [{ scale: x.interpolate({ inputRange: [0, 1], outputRange: [0.25, 1] }) }, { rotate: x.interpolate({ inputRange: [0, 1], outputRange: ['-45deg', '0deg'] }) }] }}>
            <Motif n={(i * 2 + j * 3 + ((i * j) % 2)) % 5} tons={TONS[(i * 4 + j * 3) % 9]} taille={t + 0.5} />
          </Animated.View>
        );
      })}
    </View>
  );
}

/** Des pièces de pagne qui tombent une fois, quand l'affiche est prête. */
export function Confettis({ largeur, hauteur }: { largeur: number; hauteur: number }) {
  const calme = useCalme(), v = useRef(new Animated.Value(0)).current;
  useEffect(() => {
    if (calme) v.setValue(1);
    else Animated.timing(v, { toValue: 1, duration: 1500, easing: Easing.out(Easing.cubic), useNativeDriver: true }).start();
  }, [calme, v]);
  return (
    <View style={StyleSheet.absoluteFill} pointerEvents="none" aria-hidden>
      {Array.from({ length: 22 }, (_, i) => {
        const x = ((i * 73) % 100) / 100, y = ((i * 41 + 9) % 100) / 100, t = 18 + ((i * 7) % 3) * 7;
        return (
          <Animated.View key={i} style={{ position: 'absolute', left: x * largeur - 8, top: y * hauteur * 0.66, transform: [{ translateY: v.interpolate({ inputRange: [0, 1], outputRange: [-hauteur * (0.5 + y), 0] }) }, { rotate: v.interpolate({ inputRange: [0, 1], outputRange: [`${i * 90}deg`, `${(i * 37) % 80 - 40}deg`] }) }] }}>
            <Motif n={i % 5} tons={TONS[i % 9]} taille={t} rayon={i % 2 ? 5 : t / 2} />
          </Animated.View>
        );
      })}
    </View>
  );
}

/** La carte d'identité du commerce : son logo, ou une cible de pagne. */
export const Logo = ({ uri, taille }: { uri?: string; taille: number }) => uri
  ? <Image source={{ uri }} style={{ width: taille, height: taille, borderRadius: taille / 2 }} accessibilityIgnoresInvertColors />
  : <Motif n={3} tons={[C.terre, C.or, C.creme]} taille={taille} rayon={taille / 2} />;

/* --- saisie --- */
const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
export function Saisie({ champ, valeur, changer, nomme, ...reste }: { champ: string; valeur: string; changer: (v: string) => void; nomme?: boolean } & Omit<TextInputProps, 'value' | 'onChangeText'>) {
  const [actif, setActif] = useState(false);
  const jour = new Date().getDay();
  return (
    <View style={{ gap: 8 }}>
      {nomme ? <Texte fort>{NOMS[champ]}</Texte> : null}
      <TextInput accessibilityLabel={NOMS[champ]} value={valeur} onChangeText={changer} maxLength={200} placeholder={'Ex. ' + EXEMPLES[champ]} placeholderTextColor="#857B6C"
        keyboardType={champ === 'phone' ? 'phone-pad' : 'default'} autoCorrect={false} onFocus={() => setActif(true)} onBlur={() => setActif(false)}
        style={[s.saisie, actif && { borderColor: C.nuit }]} {...reste} />
      {champ.endsWith('_date') ? (
        <View style={s.puces}>
          {['demain', ...[2, 3, 4, 5].map((n) => JOURS[(jour + n) % 7])].map((d) => (
            <Pressable key={d} accessibilityRole="button" onPress={() => changer(d)} style={s.puce}><Texte fort>{d}</Texte></Pressable>
          ))}
        </View>
      ) : null}
    </View>
  );
}
export const ChoixIntention = ({ actuelle, choisir }: { actuelle?: string | null; choisir: (v: string) => void }) => (
  <View style={{ gap: 9 }} accessibilityRole="radiogroup">
    {Object.entries(INTENTIONS).map(([cle, [nom, aide]]) => (
      <Pressable key={cle} accessibilityRole="radio" accessibilityState={{ checked: cle === actuelle }} onPress={() => choisir(cle)}
        style={[s.choix, cle === actuelle && { backgroundColor: C.or, borderColor: C.or }]}>
        <Texte fort style={{ fontSize: 18 }}>{nom}</Texte><Texte petit couleur={cle === actuelle ? C.nuit : C.doux}>{aide}</Texte>
      </Pressable>
    ))}
  </View>
);

const s = StyleSheet.create({
  tete: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 48, paddingHorizontal: 22 },
  corps: { paddingHorizontal: 22, paddingTop: 14, paddingBottom: 14, gap: 18, flexGrow: 1 },
  bas: { paddingHorizontal: 22, paddingTop: 10, gap: 10 },
  bouton: { minHeight: 60, borderRadius: 20, paddingHorizontal: 22, flexDirection: 'row', gap: 10, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' },
  saisie: { fontFamily: F.moyen, fontSize: 20, color: C.nuit, backgroundColor: C.blanc, borderWidth: 2, borderColor: C.trait, borderRadius: 16, paddingHorizontal: 16, paddingVertical: 14 },
  puces: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  puce: { minHeight: 48, justifyContent: 'center', paddingHorizontal: 17, borderRadius: 24, borderWidth: 2, borderColor: C.trait, backgroundColor: C.blanc },
  choix: { minHeight: 64, justifyContent: 'center', paddingHorizontal: 18, paddingVertical: 9, borderRadius: 16, borderWidth: 2, borderColor: C.trait, backgroundColor: C.blanc } as ViewStyle,
});
