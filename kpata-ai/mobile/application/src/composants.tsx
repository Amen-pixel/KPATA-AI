import { ReactNode, useEffect, useRef, useState } from 'react';
import { AccessibilityInfo, Animated, Easing, Pressable, ScrollView, StyleSheet, Text, TextInput, TextInputProps, View, ViewStyle } from 'react-native';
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
  retour: 'M15 5l-7 7 7 7', crayon: 'M4 20l1-4.5L16 4.5a2.1 2.1 0 0 1 3 3L8.5 19z',
  partage: 'M12 15V3.5M7.5 7.5L12 3l4.5 4.5M5 12.5V20h14v-7.5', arret: '', reglage: 'M4 7h9M17 7h3M4 17h3M11 17h9',
};
export function Icone({ nom, couleur = C.nuit, taille = 24 }: { nom: string; couleur?: string; taille?: number }) {
  const t = { stroke: couleur, strokeWidth: 2.2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, fill: 'none' };
  return (
    <Svg width={taille} height={taille} viewBox="0 0 24 24" aria-hidden>
      {nom === 'micro' && <><Rect x="8.5" y="2.5" width="7" height="12" rx="3.5" fill={couleur} /><Path {...t} d="M5 11.5a7 7 0 0 0 14 0M12 18.5V22" /></>}
      {nom === 'photo' && <><Rect {...t} x="3" y="6.5" width="18" height="13" rx="2.5" /><Circle {...t} cx="12" cy="13" r="3.6" /><Path {...t} d="M8 6.5l1.3-2.5h5.4L16 6.5" /></>}
      {nom === 'lecture' && <Path fill={couleur} d="M8 5.5v13l11-6.5z" />}
      {nom === 'pause' && <><Rect x="7" y="5" width="3.5" height="14" rx="1" fill={couleur} /><Rect x="13.5" y="5" width="3.5" height="14" rx="1" fill={couleur} /></>}
      {nom === 'reglage' && <><Circle {...t} cx="15" cy="7" r="2" /><Circle {...t} cx="9" cy="17" r="2" /></>}
      {TRAITS[nom] ? <Path {...t} d={TRAITS[nom]} /> : null}
    </Svg>
  );
}

/** Le motif wax des affiches. */
export function Frise({ largeur }: { largeur: number }) {
  const c = 56, tuiles: [string, string, number][] = [[C.terre, C.creme, 0], [C.vert, C.or, 1], [C.nuit, C.or, 2], [C.creme, C.vert, 1], [C.terre, C.nuit, 0], [C.vert, C.creme, 2]];
  const formes = (x: number) => [`M${x} ${c}l28 -56 28 56z`, `M${x + 28} 0l28 28 -28 28 -28 -28z`, `M${x} ${c}a28 56 0 0 1 56 0z`];
  return (
    <Svg width={largeur} height={c} aria-hidden>
      {Array.from({ length: Math.ceil(largeur / c) }, (_, i) => {
        const [fond, encre, f] = tuiles[i % 6];
        return [<Rect key={'f' + i} x={i * c} width={c + 0.5} height={c} fill={fond} />, <Path key={'e' + i} d={formes(i * c)[f]} fill={encre} />];
      })}
    </Svg>
  );
}

/* --- textes --- */
export const Titre = ({ children, couleur = C.nuit, petit, centre }: { children: ReactNode; couleur?: string; petit?: boolean; centre?: boolean }) => (
  <Text accessibilityRole="header" maxFontSizeMultiplier={1.25} style={{ fontFamily: F.fort, fontSize: petit ? 31 : 39, lineHeight: petit ? 34 : 42, letterSpacing: -0.7, color: couleur, textAlign: centre ? 'center' : 'left' }}>{children}</Text>
);
export const Texte = ({ children, couleur = C.nuit, fort, petit, centre, style }: { children: ReactNode; couleur?: string; fort?: boolean; petit?: boolean; centre?: boolean; style?: any }) => (
  <Text maxFontSizeMultiplier={1.4} style={[{ fontFamily: fort ? F.fort : F.moyen, fontSize: petit ? 15 : 17, lineHeight: petit ? 21 : 24, color: couleur, textAlign: centre ? 'center' : 'left' }, style]}>{children}</Text>
);

/* --- gestes --- */
type Ton = 'nuit' | 'or' | 'clair' | 'contour' | 'contourClair';
export function Bouton({ titre, onPress, ton = 'nuit', icone }: { titre: string; onPress: () => void; ton?: Ton; icone?: string }) {
  const fond = { nuit: C.nuit, or: C.or, clair: C.creme, contour: 'transparent', contourClair: 'transparent' }[ton];
  const encre = ton === 'nuit' || ton === 'contourClair' ? C.blanc : C.nuit;
  return (
    <Pressable accessibilityRole="button" onPress={onPress} android_ripple={{ color: ton === 'nuit' ? '#ffffff30' : '#211A1020' }}
      style={({ pressed }) => [s.bouton, { backgroundColor: fond, opacity: pressed ? 0.88 : 1 }, ton === 'contour' && { borderWidth: 2, borderColor: C.trait }, ton === 'contourClair' && { borderWidth: 2, borderColor: '#ffffff80' }]}>
      {icone ? <Icone nom={icone} couleur={encre} /> : null}
      <Text maxFontSizeMultiplier={1.25} style={{ fontFamily: F.fort, fontSize: 18, color: encre }}>{titre}</Text>
    </Pressable>
  );
}
export const Lien = ({ titre, onPress }: { titre: string; onPress: () => void }) => (
  <Pressable accessibilityRole="button" onPress={onPress} hitSlop={6} style={{ minHeight: 48, justifyContent: 'center' }}>
    <Texte fort style={{ textDecorationLine: 'underline' }}>{titre}</Texte>
  </Pressable>
);
export const Rond = ({ icone, nom, onPress, couleur = C.nuit }: { icone: string; nom: string; onPress: () => void; couleur?: string }) => (
  <Pressable accessibilityRole="button" accessibilityLabel={nom} onPress={onPress} style={s.rond}><Icone nom={icone} couleur={couleur} /></Pressable>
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

/** L'oiseau qui vole pendant l'attente. Immobile si le téléphone réduit les animations. */
export function Vol() {
  const v = useRef(new Animated.Value(0)).current;
  useEffect(() => {
    let boucle: Animated.CompositeAnimation | undefined;
    AccessibilityInfo.isReduceMotionEnabled().then((calme) => {
      if (calme) return;
      const vers = (toValue: number) => Animated.timing(v, { toValue, duration: 750, easing: Easing.inOut(Easing.quad), useNativeDriver: true });
      boucle = Animated.loop(Animated.sequence([vers(1), vers(0)]));
      boucle.start();
    });
    return () => boucle?.stop();
  }, [v]);
  return (
    <Animated.View style={{ transform: [{ translateY: v.interpolate({ inputRange: [0, 1], outputRange: [0, -16] }) }, { rotate: v.interpolate({ inputRange: [0, 1], outputRange: ['0deg', '-5deg'] }) }] }}>
      <Oiseau taille={136} corps={C.blanc} aile={C.or} />
    </Animated.View>
  );
}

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
        style={[s.choix, cle === actuelle && { backgroundColor: C.or, borderColor: C.nuit }]}>
        <Texte fort style={{ fontSize: 18 }}>{nom}</Texte><Texte petit couleur={cle === actuelle ? C.nuit : C.doux}>{aide}</Texte>
      </Pressable>
    ))}
  </View>
);

const s = StyleSheet.create({
  tete: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 48, paddingHorizontal: 22 },
  corps: { paddingHorizontal: 22, paddingTop: 14, paddingBottom: 14, gap: 18, flexGrow: 1 },
  bas: { paddingHorizontal: 22, paddingTop: 10, gap: 10 },
  bouton: { minHeight: 58, borderRadius: 18, paddingHorizontal: 22, flexDirection: 'row', gap: 10, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' },
  rond: { width: 48, height: 48, marginLeft: -10, borderRadius: 24, alignItems: 'center', justifyContent: 'center' },
  saisie: { fontFamily: F.moyen, fontSize: 20, color: C.nuit, backgroundColor: C.blanc, borderWidth: 2, borderColor: C.trait, borderRadius: 16, paddingHorizontal: 16, paddingVertical: 14 },
  puces: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  puce: { minHeight: 48, justifyContent: 'center', paddingHorizontal: 17, borderRadius: 24, borderWidth: 2, borderColor: C.trait, backgroundColor: C.blanc },
  choix: { minHeight: 64, justifyContent: 'center', paddingHorizontal: 18, paddingVertical: 9, borderRadius: 16, borderWidth: 2, borderColor: C.trait, backgroundColor: C.blanc } as ViewStyle,
});
