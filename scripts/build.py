#!/usr/bin/env python3
"""Génère index.html (FR), en/index.html (EN), les mentions légales, 404.html,
sitemap.xml et robots.txt à partir de scripts/template.html et des textes ci-dessous.

Le site publié est fait des fichiers générés (déjà présents dans le dépôt) :
GitHub Pages les sert tels quels, sans étape de build. Ce script ne sert
qu'après une modification des textes, du gabarit ou de assets/config.js.

    python3 scripts/build.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://kmcapitalgroup.github.io/hookline-site/'  # à changer si un domaine est choisi
BASE_PATH = '/hookline-site/'  # chemin du site sur le serveur (pour 404.html) ; '/' avec un domaine
VERSION = '20261218h'

# Les adresses viennent de assets/config.js (source unique, lue aussi par le navigateur).
_cfg = (ROOT / 'assets/config.js').read_text(encoding='utf-8')
PRODUCT_URL = re.search(r"PRODUCT_URL:\s*'([^']+)'", _cfg).group(1)

# Klap, la mascotte (dessin repris de apps/desktop/src/editor/Mascot.tsx, pose « contente »).
KLAP = '''<svg class="klap" viewBox="0 0 80 80" width="80" height="80" aria-hidden="true" focusable="false">
<ellipse cx="40" cy="74" rx="22" ry="3.5" fill="rgba(0,0,0,.35)"/>
<g class="klap-body"><rect x="11" y="27" width="58" height="42" rx="14" fill="#c6f432"/>
<rect x="11" y="27" width="58" height="6" fill="#0f1008" opacity=".9"/>
<path d="M15 27h5l-3 6h-5zM26 27h5l-3 6h-5zM37 27h5l-3 6h-5zM48 27h5l-3 6h-5zM59 27h5l-3 6h-5z" fill="#f2f2f5"/>
<g class="klap-top"><rect x="10" y="15" width="60" height="10" rx="3" fill="#17171c"/>
<path d="M16 15h5l-4 10h-5zM27 15h5l-4 10h-5zM38 15h5l-4 10h-5zM49 15h5l-4 10h-5zM60 15h5l-4 10h-5z" fill="#f2f2f5"/></g>
<ellipse cx="29" cy="46" rx="6.5" ry="7.5" fill="#fff"/><ellipse cx="51" cy="46" rx="6.5" ry="7.5" fill="#fff"/>
<g class="klap-eyes"><circle cx="29" cy="46.5" r="3.4" fill="#0f1008"/><circle cx="51" cy="46.5" r="3.4" fill="#0f1008"/>
<circle cx="30.3" cy="45" r="1.1" fill="#fff"/><circle cx="52.3" cy="45" r="1.1" fill="#fff"/></g>
<ellipse cx="21" cy="57" rx="4" ry="2.4" fill="#ff8b97" opacity=".45"/><ellipse cx="59" cy="57" rx="4" ry="2.4" fill="#ff8b97" opacity=".45"/>
<path d="M31 57 Q40 67 49 57 Z" fill="#0f1008" stroke="#0f1008" stroke-width="2.2" stroke-linecap="round"/></g>
</svg>'''


def kara(words):
    """Titre façon sous-titres karaoké : chaque mot est surligné à son tour."""
    return ' '.join(f'<span style="--i:{i}">{html.escape(w)}</span>' for i, w in enumerate(words))


FR = dict(
    lang='fr', locale='fr_FR', alt_lang='en', alt_short='EN', alt_title='English',
    meta_title='Hookline — l’éditeur vidéo et le studio live pilotés par la voix et vos agents IA',
    meta_desc='Montez Shorts, Reels, TikTok, podcasts et documentaires, diffusez vos lives, à la voix ou avec Claude, Codex et Gemini via MCP. Pour macOS. Licences Fondateur gratuites en nombre limité.',
    og_desc='Montage de Shorts, podcasts et documentaires, studio live, et agents IA (Claude, Codex, Gemini) branchés par MCP. Licences Fondateur gratuites en nombre limité.',
    og_alt='Hookline, l’éditeur vidéo piloté à la voix et par vos agents IA',
    ld_offer='Licence Fondateur gratuite à vie, limitée à 300 licences',
    skip='Aller au contenu', nav_label='Sections',
    nav_edit='Montage', nav_agents='Agents IA', nav_live='Live', nav_pricing='Tarifs', nav_download='Licence gratuite',
    hero_kicker='Éditeur vidéo et studio live pour créateurs',
    hero_h1_words=['Dites-le.', 'Hookline', 'le', 'monte.'],
    hero_lead='Shorts, Reels, TikTok, podcasts, documentaires et lives. Pendant la lecture, dites « coupe ici » ou « zoom lent » : c’est fait. Et tout ce que fait l’interface, Claude, Codex ou Gemini peuvent le faire pour vous, sous vos yeux.',
    cta_free='Obtenir ma licence gratuite', cta_tour='Voir l’éditeur',
    hero_note='Mac Apple Silicon, Windows en alpha. Une licence gratuite est nécessaire pour utiliser Hookline.',
    slots_fallback='300 licences Fondateur gratuites : places limitées',
    slots_bar_label='Licences Fondateur déjà attribuées',
    slots_sub='Les licences Fondateur sont attribuées dans l’app, à l’inscription, jusqu’à la dernière.',
    vid_play='Lire la vidéo', vid_pause='Mettre la vidéo en pause',
    film_h2='Hookline en une minute',
    film_lead='L’app en action : coupe à la voix, silences, sous-titres karaoké, coach, agent IA, studio live, puis l’activation de votre licence.',
    film_sound='Regarder avec le son',
    film_cap='Film fait avec de vraies prises d’écran de l’app en fonctionnement. Le compte à rebours des licences y est une illustration. Sans voix off.',
    klap_bubble='« Sous-titres karaoké »',
    hero_cap='Capture réelle de l’app, cadrée et légendée : silences coupés, « euh » retirés, sous-titres karaoké, puis lecture du Short 9:16 tiré d’un clip 16:9.',
    tl_label='Sommaire', tr_titles='Titres', tr_cams='Caméras', tr_ai='B-roll / IA', tr_end='Fin',
    tl_create='Créer', tl_studio='Studio IA',
    edit_h2='Un montage pro, sans lire de mode d’emploi',
    edit_lead='Quatre modes (Short, Podcast, Documentaire, YouTube long) qui adaptent le format et les outils. Les réglages par défaut marchent du premier coup ; la puissance reste à portée de raccourci.',
    f1_t='Montage par le texte', f1_d='La transcription s’affiche comme un document. Supprimez des mots, la vidéo est coupée au bon endroit.',
    f1_alt='L’éditeur en mode Short : transcription à gauche, aperçu 9:16 au centre, timeline multipiste en bas.',
    f2_t='Silences et « euh » coupés', f2_d='Un clic pour chacun. Dans la capture, la vidéo passe de 19,8 s à 12,6 s.',
    f2_alt='Les hésitations restent visibles, barrées, dans le texte après « Retirer les euh ».',
    f3_t='Sous-titres et titres animés', f3_d='5 styles de sous-titres dont karaoké, placés dans les zones sûres de chaque plateforme. Accroches, lower-thirds, chiffres clés.',
    f3_alt='Sous-titres karaoké dans l’aperçu : le mot prononcé est surligné.',
    f4_t='84 effets et transitions', f4_d='Mouvement, vitesse, couleur, style, incrustation, 20 transitions, 10 effets audio. Étalonnage plan par plan avec looks en un clic.',
    f4_alt='Titre d’accroche et étalonnage Néon appliqué depuis le panneau Effets.',
    f5_t='Coach « algorithme »', f5_d='Un score pour Shorts, TikTok, Reels ou YouTube : accroche, rythme, zones sûres, durée, boucle. Chaque remarque a un bouton Corriger.',
    f5_alt='Le coach Shorts note le montage 98 sur 100 avec des conseils mesurables.',
    f6_t='Export par plateforme', f6_d='Shorts, TikTok, Reels, Instagram 4:5, YouTube, podcast. MP4, HEVC, ProRes, WAV, MP3, jusqu’en 4K.',
    f6_alt='La fenêtre d’export avec les formats recommandés selon le mode.',
    m1_t='Recadrage qui suit le sujet.', m1_d='Du 16:9 au 9:16, 1:1 ou 4:5 : les visages sont détectés sur votre Mac et gardés hors des boutons des applis.',
    m2_t='Son pro en local.', m2_d='Voix studio en un clic, réduction de bruit IA, égaliseur, musique baissée sous la voix, volume final à −14 LUFS.',
    m3_t='Images clés.', m3_d='Position, échelle, rotation, opacité, volume et effets s’animent plan par plan, avec courbes.',
    m4_t='Palette de commandes.', m4_d='⌘K, tapez « zoom », choisissez « Zoom lent ici ». Raccourcis J/K/L, C, ⌘Z sur 100 niveaux.',
    m5_t='Skills.', m5_d='Six recettes de montage fournies (coupes rythmées, nettoyage podcast, fin en boucle…), et les vôtres.',
    m6_t='Français et anglais.', m6_d='Interface, commandes vocales, transcription et tutoriels dans les deux langues.',
    voice_h2='Klap vous écoute pendant la lecture',
    voice_lead='Klap, la mascotte de Hookline, transforme ce que vous dites en retour placé à l’instant précis où vous l’avez dit. Ce qu’il ne comprend pas, il le transmet à votre agent IA.',
    voice_examples='Exemples de phrases',
    v1='« coupe ici »', v2='« enlève les silences »', v3='« mets son nom en bas »', v4='« zoom lent »', v5='« baisse la musique »',
    voice_fine='La transcription est faite sur votre ordinateur par whisper.cpp : rien ne part sur Internet. Le micro se coupe d’un clic.',
    ag_h2='Piloté par vos agents IA, en direct',
    ag_lead='Hookline embarque un serveur MCP de plus de 80 outils. Branchez Claude, Codex ou Gemini en un clic : ils travaillent sur le projet ouvert, et vous voyez chaque modification arriver dans l’éditeur.',
    ag_cap='Capture réelle : un agent ajoute un lower-third puis un étalonnage Cinéma, l’éditeur se met à jour avec « Projet mis à jour par un agent · Annuler ».',
    ag1='Tout ce que fait l’interface existe en outil pour les agents : coupes, sous-titres, effets, son, couleur, recadrage, export.',
    ag2='Les modifications d’un agent s’annulent avec ⌘Z, comme les vôtres.',
    ag3='Branchement depuis Réglages, avec confirmation et copie de sauvegarde du fichier de configuration.',
    ag4='Le pont entre l’agent et l’app reste sur votre machine (127.0.0.1, jeton aléatoire).',
    rpc_label='Extrait d’une vraie session MCP',
    ag_works='Fonctionne avec',
    gal_h='Ce que vous dites à l’agent, ce que Hookline fait',
    gal_lead='Trois consignes, les outils que l’agent appelle, et le résultat dans l’éditeur.',
    gal1_say='« Fais-en un Short vertical, sans les silences ni les “euh”. »',
    gal1_res='Avant : clip 16:9 de 19,8 s. Après : Short 9:16 de 12,6 s (ici avec les sous-titres et le titre des deux consignes suivantes).',
    gal1_alt='Capture réelle : à gauche le clip 16:9 d’origine, à droite le Short 9:16 obtenu, avec titre d’accroche et sous-titres.',
    gal2_say='« Ajoute des sous-titres karaoké. »',
    gal2_res='Le mot prononcé s’allume, ligne par ligne.',
    gal2_alt='Capture réelle de l’aperçu : sous-titre karaoké « je vous montre comment », le mot « comment » en jaune.',
    gal3_say='« Mets un titre d’accroche : Un Short en 2 minutes. »',
    gal3_res='Les mots entre étoiles prennent la couleur d’accent.',
    gal3_alt='Capture réelle de l’aperçu : titre d’accroche « Un Short en 2 minutes » en haut du Short.',
    gal_note='Captures réelles de l’app, sur un clip de test (voix de synthèse). Les consignes sont des exemples de phrases ; les appels affichés sont ceux réellement exécutés par le serveur MCP de Hookline.',
    cv_h2='Créer une vidéo à partir d’un sujet',
    cv_lead='Images animées, voix, musique, sous-titres : une vidéo complète, construite à partir d’un storyboard. Les images sont dessinées par Hookline sur votre ordinateur, gratuitement et hors ligne.',
    cv1_t='Choisissez un style visuel', cv1_d='Une galerie de styles, en 9:16 ou 16:9.',
    cv2_t='Donnez le sujet', cv2_d='Par exemple « Et si tu étais né à Paris en 1889 ? ».',
    cv3_t='Choisissez qui écrit', cv3_d='Votre agent IA, votre propre texte, ou un storyboard JSON pour les pros.',
    cv4_t='Regardez-la se construire', cv4_d='Puis modifiez tout dans l’éditeur, comme n’importe quel projet.',
    onair='En direct', live_h2='Studio live intégré',
    live_lead='Scènes, décors animés, alertes et diffusion sur plusieurs plateformes à la fois, sans OBS. Le copilote repère vos meilleurs moments pour en faire des Shorts.',
    live_alt='Le studio Live : scènes, programme 16:9 et sortie 9:16 recomposée, mixeur, destinations, copilote et chat.',
    live_cap='Capture réelle du studio. Sans jeu ni caméra sur la machine de capture, la source « jeu » affiche une mire.',
    l1_t='Scènes et sources', l1_d='Scènes F1 à F6, webcam avec fond retiré, capture d’écran ou de jeu, chat, dons, sondages.',
    l2_t='Décors', l2_d='Six décors animés, quatre mises en page, et n’importe quel fichier 3D .glb en fond.',
    l3_t='Alertes', l3_d='Follow, abonnement, don, raid, cadeaux TikTok, avec animations et lecture vocale des dons.',
    l4_t='16:9 et 9:16 en même temps', l4_d='Une sortie pour Twitch et YouTube, une recomposée pour TikTok.',
    l5_t='Multistream', l5_d='Plusieurs destinations RTMP(S), enregistrement local, clip des 30 dernières secondes.',
    l6_t='Copilote et voix', l6_d='Pics d’activité du chat repérés, insultes masquées. « Hookline, passe en scène Discussion ».',
    soon='Bientôt',
    st_h2='Studio IA : séries et mini-films avec vos propres clés',
    st_lead='Un mode optionnel pour aller plus loin : branchez vos comptes fal.ai et ElevenLabs, et Hookline génère les images, les anime et donne une voix à vos personnages.',
    st_fine='Hookline reste local : les coûts de génération sont facturés par le fournisseur, sur votre compte. Vos clés sont chiffrées sur votre ordinateur et envoyées uniquement au service concerné.',
    s1_t='Images', s1_d='Générées avec votre clé fal.ai.',
    s2_t='Animation avec Kling', s2_d='Les images prennent vie, plan par plan.',
    s3_t='Voix des personnages', s3_d='Avec votre compte ElevenLabs.',
    s4_t='Bible de série', s4_d='Personnages et univers gardés d’un épisode à l’autre.',
    s5_t='Contrôle qualité automatique', s5_d='Et un plafond de dépenses par session.',
    pr_h2='Tarifs',
    pr_lead='Hookline demande une licence. Les premières sont gratuites, à vie.',
    p1_name='Licence Fondateur', p1_amount='Gratuite', p1_qual='À vie, 300 licences au total',
    p1_a='Toutes les fonctions de montage et de live', p1_b='Agents IA par MCP', p1_c='Téléchargement direct depuis ce site',
    p1_cta='Obtenir ma licence gratuite',
    p2_name='Licence à vie', p2_qual='Prix de lancement pour les 500 premières licences à vie vendues, puis 149 €',
    p2_amount='79 €', p2_was='149 €', p2_was_sr='Prix normal :', p2_now_sr='prix de lancement :',
    p2_ld='Prix de lancement pour les 500 premières licences à vie', p2_ld_normal='Prix normal de la licence à vie',
    p2_a='Un paiement, Hookline pour toujours', p2_b='Quand les licences Fondateur sont épuisées',
    p2_cta='Voir les licences payantes',
    p3_name='Abonnement', p3_amount='9 €', p3_per='/ mois', p3_qual='ou 69 € par an',
    p3_a='Payez au mois ou à l’année', p3_b='Toutes les fonctions de montage et de live',
    p3_cta='Voir l’abonnement', p3_ld_m='Abonnement mensuel', p3_ld_y='Abonnement annuel',
    full_p2='79 € pour les 500 premières licences à vie vendues, puis 149 €', full_p3='9 € par mois ou 69 € par an',
    pr_fine='Le Studio IA, optionnel, utilise vos propres comptes fal.ai et ElevenLabs, facturés par ces services.',
    faq_h2='Questions fréquentes',
    q1='Pourquoi faut-il une licence, même gratuite ?',
    a1='La licence active Hookline sur vos ordinateurs (jusqu’à 3 Mac). Les 300 licences Fondateur sont gratuites à vie, mais il n’y en aura pas d’autres : le compteur de cette page indique combien il en reste.',
    q2='Que se passe-t-il quand les licences gratuites sont toutes attribuées ?',
    a2='Le téléchargement reste ouvert, mais l’app ne propose plus de licence gratuite. Hookline reste disponible avec la licence à vie (149 €, au prix de lancement de 79 € pour les 500 premières licences à vie vendues) ou avec l’abonnement (9 € par mois ou 69 € par an).',
    q3='Mes vidéos sont-elles envoyées sur Internet ?',
    a3='Non. Le montage, la transcription (whisper.cpp) et la détection des visages se font sur votre ordinateur. Sans action de votre part, Hookline ne contacte que kmcpg.net, pour la licence et les mises à jour. Si vous cochez « Envoyer les rapports de plantage » (désactivé par défaut, au premier lancement ou dans Réglages > Général), un rapport technique sans vidéo, nom de fichier, chemin ni email part via kmcpg.net vers Sentry, hébergé dans l’Union européenne.',
    q4='Faut-il une connexion permanente ?',
    a4='Non. Hookline fonctionne hors ligne, avec 14 jours de tolérance après la dernière vérification de licence réussie.',
    q5='Où sont stockées mes clés fal.ai et ElevenLabs ?',
    a5='Uniquement sur votre ordinateur, chiffrées. Elles ne sont jamais écrites dans un projet, jamais affichées, et ne partent que vers le service concerné.',
    q6='Quels agents IA puis-je brancher ?',
    a6='Claude Desktop, Claude Code, Codex, Gemini CLI et Cursor sont détectés et branchés en un clic depuis l’app. Tout client MCP peut aussi lancer le serveur intégré.',
    q7='Quel ordinateur faut-il ?',
    a7='Un Mac Apple Silicon avec macOS 13 ou plus récent. La version Windows est en alpha : elle est destinée aux testeurs, attendez-vous à des manques.',
    q8='Hookline est-il disponible en anglais ?',
    a8='Oui. L’interface, les commandes vocales, la transcription et les tutoriels existent en français et en anglais, et se changent sans redémarrer.',
    q9='Combien coûte vraiment le Studio IA ?',
    a9='Rien chez nous : le Studio IA est optionnel et utilise vos propres comptes, facturés directement par ces services. Tarifs fal.ai relevés le 18 décembre 2026 : 0,0398 $ par image (Nano Banana), 0,157 $ par seconde de vidéo (Kling v4, soit environ 0,79 $ pour un plan de 5 secondes). Voix ElevenLabs (eleven_v3) : 1 crédit par caractère, décompté de votre abonnement ElevenLabs. Avant chaque génération, Hookline affiche le coût estimé et attend votre accord. Le montage, les sous-titres et les effets ne coûtent rien de plus.',
    dl_h2='Votre licence gratuite et le téléchargement',
    dl_lead='Choisissez votre système : le téléchargement démarre aussitôt sur cette page, depuis les serveurs kmcpg.net. Vous créez ensuite votre compte dans l’app, et tant qu’il reste des licences Fondateur, la vôtre est gratuite à vie.',
    how1='Choisissez macOS ou Windows.', how2='Le téléchargement démarre ici, depuis kmcpg.net.', how3='Ouvrez Hookline et créez votre compte : la licence Fondateur gratuite s’active tant qu’il en reste.',
    f_email='Email', f_email_ph='vous@exemple.fr', f_platform='Système', f_mac_note='Apple Silicon',
    f_consent='J’accepte que KM Capital Group utilise mon email pour créer ma licence et me l’envoyer.',
    f_privacy='Aucune donnée demandée pour télécharger.',
    f_privacy_link='Données personnelles', privacy_anchor='#donnees',
    f_submit='Télécharger Hookline',
    ok_h='Le téléchargement est lancé',
    ok_p='Le téléchargement de Hookline démarre depuis kmcpg.net.',
    ok1='Installez Hookline (sur Mac : glissez l’app dans Applications).', ok2='Ouvrez l’app.', ok3='Créez votre compte dans l’app : votre licence Fondateur s’active.',
    ok_manual='Le téléchargement ne démarre pas ?', ok_manual_link='Télécharger Hookline',
    full_h='Les licences gratuites sont toutes attribuées',
    full_p='Merci à tous les Fondateurs. Vous pouvez toujours télécharger Hookline : l’app vous propose une licence payante.',
    full_cta='Voir les licences payantes',
    ft_by='Une application KM Capital Group.', ft_nav='Liens', ft_contact='Contact',
    ft_legal='Mentions légales', legal_href='mentions-legales/', ft_rights='Tous droits réservés.',
    # Textes utilisés par assets/site.js
    js=dict(
        slotsLeft={'one': '{n} licence Fondateur gratuite restante sur {q}', 'other': '{n} licences Fondateur gratuites restantes sur {q}'},
        slotsUnlimited='Licences gratuites disponibles',
        slotsFull='Licences Fondateur gratuites : complet',
        slotsSub='{t} déjà attribuées, dans l’app, à l’inscription.',
        slotsFallback='300 licences Fondateur gratuites : places limitées',
        slotsSubFull='Toutes les licences Fondateur sont attribuées : Hookline reste téléchargeable avec une licence payante.',
        ctaFull='Voir les licences', ctaFullNav='Licences',
        sending='Envoi en cours…',
        errEmail='Indiquez une adresse email valide, par exemple vous@exemple.fr.',
        errConsent='Cochez la case pour que nous puissions créer votre licence.',
        errPlatform='Choisissez macOS ou Windows.',
        errWinSoon='Windows alpha bientôt : cette version n’est pas encore publiée. Choisissez macOS ou revenez un peu plus tard.',
        errRate='Trop de tentatives. Patientez quelques minutes puis réessayez.',
        errNetwork='Le serveur des licences ne répond pas. Vérifiez votre connexion et réessayez.',
        errServer='Le serveur des licences a renvoyé une erreur. Réessayez dans un instant.',
        okFile='Le téléchargement de {file} ({v}) démarre depuis kmcpg.net.',
        okNoMail='L’email avec la clé n’a pas pu partir : connectez-vous simplement dans l’app avec la même adresse.',
        okMock='Démo : aucun fichier n’est téléchargé.',
        play='Lire la vidéo', pause='Mettre la vidéo en pause',
        klapLines=['« coupe ici »', '« enlève les silences »', '« mets son nom en bas »', '« zoom lent »', '« baisse la musique »'],
    ),
)

EN = dict(
    lang='en', locale='en_US', alt_lang='fr', alt_short='FR', alt_title='Français',
    meta_title='Hookline — the video editor and live studio you drive with your voice and AI agents',
    meta_desc='Edit Shorts, Reels, TikToks, podcasts and documentaries and stream your lives, by voice or with Claude, Codex and Gemini through MCP. For macOS. Limited free Founder licenses.',
    og_desc='Edit Shorts, podcasts and documentaries, run a live studio, and plug in AI agents (Claude, Codex, Gemini) through MCP. Limited free Founder licenses.',
    og_alt='Hookline, the video editor you drive with your voice and your AI agents',
    ld_offer='Free lifetime Founder license, limited to 300 licenses',
    skip='Skip to content', nav_label='Sections',
    nav_edit='Editing', nav_agents='AI agents', nav_live='Live', nav_pricing='Pricing', nav_download='Free license',
    hero_kicker='Video editor and live studio for creators',
    hero_h1_words=['Say', 'it.', 'Hookline', 'cuts', 'it.'],
    hero_lead='Shorts, Reels, TikToks, podcasts, documentaries and lives. During playback, say “cut here” or “slow zoom” and it’s done. Anything the interface does, Claude, Codex or Gemini can do for you while you watch.',
    cta_free='Get my free license', cta_tour='See the editor',
    hero_note='Apple Silicon Macs, Windows in alpha. A free license is required to use Hookline.',
    slots_fallback='300 free Founder licenses: limited spots',
    slots_bar_label='Founder licenses already claimed',
    slots_sub='Founder licenses are given in the app, at sign-up, until the last one.',
    vid_play='Play video', vid_pause='Pause video',
    film_h2='Hookline in one minute',
    film_lead='The app in action: cutting by voice, silences, karaoke captions, the coach, an AI agent, the live studio, then activating your license.',
    film_sound='Watch with sound',
    film_cap='Made from real screen recordings of the app at work. The license countdown is an illustration. No voice-over.',
    klap_bubble='“Karaoke captions”',
    hero_cap='Real capture of the app (French interface), framed and captioned: silences cut, filler words removed, karaoke captions, then the 9:16 Short made from a 16:9 clip plays.',
    tl_label='Contents', tr_titles='Titles', tr_cams='Cameras', tr_ai='B-roll / AI', tr_end='End',
    tl_create='Create', tl_studio='AI Studio',
    edit_h2='Pro editing, no manual required',
    edit_lead='Four modes (Short, Podcast, Documentary, long YouTube) that adapt the format and the tools. Defaults work the first time; the power stays one shortcut away.',
    f1_t='Edit by text', f1_d='The transcript reads like a document. Delete words and the video is cut in the right place.',
    f1_alt='The editor in Short mode: transcript on the left, 9:16 preview in the middle, multitrack timeline at the bottom.',
    f2_t='Silences and “ums” removed', f2_d='One click each. In the capture, the video goes from 19.8 s to 12.6 s.',
    f2_alt='Hesitations stay visible, struck through, in the transcript after removing the ums.',
    f3_t='Captions and animated titles', f3_d='5 caption styles including karaoke, kept inside each platform’s safe zones. Hooks, lower thirds, key figures.',
    f3_alt='Karaoke captions in the preview: the spoken word is highlighted.',
    f4_t='84 effects and transitions', f4_d='Motion, speed, color, style, keying, 20 transitions, 10 audio effects. Per-shot color grading with one-click looks.',
    f4_alt='A hook title and the Neon grade applied from the Effects panel.',
    f5_t='“Algorithm” coach', f5_d='A score for Shorts, TikTok, Reels or YouTube: hook, pacing, safe zones, length, loop. Every note has a Fix button.',
    f5_alt='The Shorts coach scores the edit 98 out of 100 with measurable advice.',
    f6_t='Export per platform', f6_d='Shorts, TikTok, Reels, Instagram 4:5, YouTube, podcast. MP4, HEVC, ProRes, WAV, MP3, up to 4K.',
    f6_alt='The export window with the formats recommended for the mode.',
    m1_t='Reframing that follows the subject.', m1_d='From 16:9 to 9:16, 1:1 or 4:5: faces are detected on your Mac and kept clear of the apps’ buttons.',
    m2_t='Pro sound, locally.', m2_d='One-click studio voice, AI noise reduction, EQ, music ducked under the voice, final loudness at −14 LUFS.',
    m3_t='Keyframes.', m3_d='Position, scale, rotation, opacity, volume and effects animate per shot, with curves.',
    m4_t='Command palette.', m4_d='⌘K, type “zoom”, pick “Slow zoom here”. J/K/L, C and 100 levels of ⌘Z.',
    m5_t='Skills.', m5_d='Six editing recipes included (rhythmic cuts, podcast cleanup, looping ending…), plus your own.',
    m6_t='French and English.', m6_d='Interface, voice commands, transcription and tutorials in both languages.',
    voice_h2='Klap listens while you watch',
    voice_lead='Klap, Hookline’s mascot, turns what you say into a note placed at the exact moment you said it. Whatever it doesn’t understand goes to your AI agent.',
    voice_examples='Example phrases',
    v1='“cut here”', v2='“remove the silences”', v3='“put her name at the bottom”', v4='“slow zoom”', v5='“lower the music”',
    voice_fine='Transcription runs on your computer with whisper.cpp: nothing goes online. One click mutes the mic.',
    ag_h2='Driven by your AI agents, live',
    ag_lead='Hookline ships with an MCP server of more than 80 tools. Connect Claude, Codex or Gemini in one click: they work on the open project and you watch every change land in the editor.',
    ag_cap='Real capture: an agent adds a lower third then a Cinema grade, and the editor updates with “Project updated by an agent · Undo”.',
    ag1='Everything the interface does exists as an agent tool: cuts, captions, effects, sound, color, reframing, export.',
    ag2='An agent’s changes undo with ⌘Z, just like yours.',
    ag3='Connect from Settings, with a confirmation and a backup copy of the config file.',
    ag4='The bridge between the agent and the app stays on your machine (127.0.0.1, random token).',
    rpc_label='Excerpt from a real MCP session',
    ag_works='Works with',
    gal_h='What you tell your agent, what Hookline does',
    gal_lead='Three requests, the tools the agent calls, and the result in the editor.',
    gal1_say='“Make it a vertical Short, without the silences or the ums.”',
    gal1_res='Before: 19.8 s 16:9 clip. After: 12.6 s 9:16 Short (shown with the captions and title from the next two requests).',
    gal1_alt='Real capture: on the left the original 16:9 clip, on the right the resulting 9:16 Short with a hook title and captions.',
    gal2_say='“Add karaoke captions.”',
    gal2_res='The spoken word lights up, line by line.',
    gal2_alt='Real capture of the preview: karaoke caption with the current word highlighted in yellow.',
    gal3_say='“Add a hook title: A Short in 2 minutes.”',
    gal3_res='Words between asterisks take the accent color.',
    gal3_alt='Real capture of the preview: hook title “Un Short en 2 minutes” at the top of the Short.',
    gal_note='Real captures of the app, on a test clip (synthetic voice, French). The requests are example phrasings; the calls shown are the ones actually run by Hookline’s MCP server.',
    cv_h2='Create a video from a topic',
    cv_lead='Animated images, voice, music, captions: a complete video built from a storyboard. Images are drawn by Hookline on your computer, free and offline.',
    cv1_t='Pick a visual style', cv1_d='A gallery of styles, in 9:16 or 16:9.',
    cv2_t='Give the topic', cv2_d='For example “What if you were born in Paris in 1889?”.',
    cv3_t='Choose who writes', cv3_d='Your AI agent, your own text, or a JSON storyboard for pros.',
    cv4_t='Watch it build', cv4_d='Then change anything in the editor, like any other project.',
    onair='On air', live_h2='A built-in live studio',
    live_lead='Scenes, animated backdrops, alerts and streaming to several platforms at once, without OBS. The copilot spots your best moments to turn into Shorts.',
    live_alt='The Live studio: scenes, 16:9 program and recomposed 9:16 output, mixer, destinations, copilot and chat.',
    live_cap='Real capture of the studio (French interface). With no game or camera on the capture machine, the game source shows a test pattern.',
    l1_t='Scenes and sources', l1_d='Scenes F1 to F6, webcam with background removed, screen or game capture, chat, donations, polls.',
    l2_t='Backdrops', l2_d='Six animated backdrops, four layouts, and any .glb 3D file as a background.',
    l3_t='Alerts', l3_d='Follow, sub, donation, raid, TikTok gifts, with animations and spoken donations.',
    l4_t='16:9 and 9:16 at once', l4_d='One output for Twitch and YouTube, one recomposed for TikTok.',
    l5_t='Multistream', l5_d='Several RTMP(S) destinations, local recording, clip of the last 30 seconds.',
    l6_t='Copilot and voice', l6_d='Chat activity peaks spotted, insults hidden. “Hookline, switch to scene Talk”.',
    soon='Coming soon',
    st_h2='AI Studio: series and short films with your own keys',
    st_lead='An optional mode to go further: connect your fal.ai and ElevenLabs accounts, and Hookline generates images, animates them and gives your characters a voice.',
    st_fine='Hookline stays local: generation costs are billed by the provider, on your account. Your keys are encrypted on your computer and only sent to the service they belong to.',
    s1_t='Images', s1_d='Generated with your fal.ai key.',
    s2_t='Animation with Kling', s2_d='Images come to life, shot by shot.',
    s3_t='Character voices', s3_d='With your ElevenLabs account.',
    s4_t='Series bible', s4_d='Characters and world kept from one episode to the next.',
    s5_t='Automatic quality check', s5_d='And a spending cap per session.',
    pr_h2='Pricing',
    pr_lead='Hookline needs a license. The first ones are free, for life.',
    p1_name='Founder license', p1_amount='Free', p1_qual='For life, 300 licenses in total',
    p1_a='Every editing and live feature', p1_b='AI agents through MCP', p1_c='Direct download from this site',
    p1_cta='Get my free license',
    p2_name='Lifetime license', p2_qual='Launch price for the first 500 lifetime licenses sold, then €149',
    p2_amount='€79', p2_was='€149', p2_was_sr='Regular price:', p2_now_sr='launch price:',
    p2_ld='Launch price for the first 500 lifetime licenses', p2_ld_normal='Regular price of the lifetime license',
    p2_a='Pay once, keep Hookline forever', p2_b='Once the Founder licenses are gone',
    p2_cta='See paid licenses',
    p3_name='Subscription', p3_amount='€9', p3_per='/ month', p3_qual='or €69 per year',
    p3_a='Pay monthly or yearly', p3_b='Every editing and live feature',
    p3_cta='See the subscription', p3_ld_m='Monthly subscription', p3_ld_y='Yearly subscription',
    full_p2='€79 for the first 500 lifetime licenses sold, then €149', full_p3='€9 per month or €69 per year',
    pr_fine='The optional AI Studio uses your own fal.ai and ElevenLabs accounts, billed by those services.',
    faq_h2='Questions',
    q1='Why do I need a license, even a free one?',
    a1='The license activates Hookline on your computers (up to 3 Macs). The 300 Founder licenses are free for life, and there will be no more: the counter on this page shows how many are left.',
    q2='What happens once every free license is claimed?',
    a2='Downloads stay open, but the app no longer offers a free license. Hookline stays available with the lifetime license (€149, at a launch price of €79 for the first 500 lifetime licenses sold) or with the subscription (€9 per month or €69 per year).',
    q3='Are my videos sent online?',
    a3='No. Editing, transcription (whisper.cpp) and face detection run on your computer. Unless you act, Hookline only contacts kmcpg.net, for the license and updates. If you tick “Send crash reports” (off by default, at first launch or in Settings > General), a technical report with no video, file name, path or email goes through kmcpg.net to Sentry, hosted in the European Union.',
    q4='Do I need to stay online?',
    a4='No. Hookline works offline, with a 14-day grace period after the last successful license check.',
    q5='Where are my fal.ai and ElevenLabs keys stored?',
    a5='Only on your computer, encrypted. They are never written into a project, never displayed, and only sent to the service they belong to.',
    q6='Which AI agents can I connect?',
    a6='Claude Desktop, Claude Code, Codex, Gemini CLI and Cursor are detected and connected in one click from the app. Any MCP client can also launch the built-in server.',
    q7='What computer do I need?',
    a7='An Apple Silicon Mac with macOS 13 or later. The Windows version is in alpha: it is meant for testers, so expect gaps.',
    q8='Is Hookline available in English?',
    a8='Yes. The interface, voice commands, transcription and tutorials exist in French and English, and switch without a restart.',
    q9='What does the AI Studio really cost?',
    a9='Nothing on our side: the AI Studio is optional and uses your own accounts, billed directly by those services. fal.ai prices checked on December 18, 2026: $0.0398 per image (Nano Banana), $0.157 per second of video (Kling v4, about $0.79 for a 5-second shot). ElevenLabs voices (eleven_v3): 1 credit per character, taken from your ElevenLabs plan. Before each generation, Hookline shows the estimated cost and waits for your approval. Editing, captions and effects cost nothing extra.',
    dl_h2='Your free license and download',
    dl_lead='Pick your system: the download starts right on this page, from the kmcpg.net servers. You then create your account in the app, and while Founder licenses remain, yours is free for life.',
    how1='Choose macOS or Windows.', how2='The download starts here, from kmcpg.net.', how3='Open Hookline and create your account: the free Founder license activates while some remain.',
    f_email='Email', f_email_ph='you@example.com', f_platform='System', f_mac_note='Apple Silicon',
    f_consent='I agree that KM Capital Group uses my email to create my license and send it to me.',
    f_privacy='No personal data needed to download.',
    f_privacy_link='Personal data', privacy_anchor='#data',
    f_submit='Download Hookline',
    ok_h='Your download has started',
    ok_p='The Hookline download is starting from kmcpg.net.',
    ok1='Install Hookline (on a Mac: drag the app into Applications).', ok2='Open the app.', ok3='Create your account in the app: your Founder license activates.',
    ok_manual='Download not starting?', ok_manual_link='Download Hookline',
    full_h='Every free license has been claimed',
    full_p='Thank you, Founders. You can still download Hookline: the app offers a paid license.',
    full_cta='See paid licenses',
    ft_by='An app by KM Capital Group.', ft_nav='Links', ft_contact='Contact',
    ft_legal='Legal notice', legal_href='en/legal/', ft_rights='All rights reserved.',
    js=dict(
        slotsLeft={'one': '{n} free Founder license left out of {q}', 'other': '{n} free Founder licenses left out of {q}'},
        slotsUnlimited='Free licenses available',
        slotsFull='Free Founder licenses: all claimed',
        slotsSub='{t} already claimed, in the app, at sign-up.',
        slotsFallback='300 free Founder licenses: limited spots',
        slotsSubFull='Every Founder license has been claimed: Hookline remains downloadable with a paid license.',
        ctaFull='See licenses', ctaFullNav='Licenses',
        sending='Sending…',
        errEmail='Enter a valid email address, for example you@example.com.',
        errConsent='Tick the box so we can create your license.',
        errPlatform='Choose macOS or Windows.',
        errWinSoon='Windows alpha coming soon: this build isn’t released yet. Choose macOS or come back a little later.',
        errRate='Too many attempts. Wait a few minutes, then try again.',
        errNetwork='The license server isn’t responding. Check your connection and try again.',
        errServer='The license server returned an error. Try again in a moment.',
        okFile='The download of {file} ({v}) is starting from kmcpg.net.',
        okNoMail='The email with the key could not be sent: just sign in from the app with the same address.',
        okMock='Demo: no file is downloaded.',
        play='Play video', pause='Pause video',
        klapLines=['“cut here”', '“remove the silences”', '“put her name at the bottom”', '“slow zoom”', '“lower the music”'],
    ),
)

# Visiteur sans français dans ses langues : version anglaise, sauf choix explicite (comme optimac-site).
REDIRECT_FR = '''<script>
    try {
      if (!localStorage.getItem('hookline-lang') && !(navigator.languages || [navigator.language]).some(function (l) { return /^fr/i.test(l); })) location.replace('en/' + location.search + location.hash);
    } catch (e) {}
  </script>'''


NBSP = '\u00a0'
NNBSP = '\u202f'


def _fr(s):
    # Espaces insécables de la typographie française : « mot », a : b, quoi ?
    s = s.replace('« ', '«' + NBSP).replace(' »', NBSP + '»')
    s = re.sub(r'(\d) €', r'\1' + NBSP + '€', s)
    return re.sub(r' ([:;?!])', NNBSP + r'\1', s)


def french_spacing(obj):
    if isinstance(obj, str):
        return obj if obj.startswith('http') else _fr(obj)
    if isinstance(obj, list):
        return [french_spacing(x) for x in obj]
    if isinstance(obj, dict):
        return {k: french_spacing(v) for k, v in obj.items()}
    return obj


def render(tpl, d, base, url, alt_href, redirect=''):
    # Les textes sont échappés ; seules les valeurs ajoutées ensuite contiennent du HTML.
    if d['lang'] == 'fr':
        d = french_spacing(d)
    vals = {k: html.escape(v, quote=True) for k, v in d.items() if isinstance(v, str)}
    js = json.dumps(d['js'], ensure_ascii=False).replace('</', '<\\/')
    vals.update(
        hero_h1=kara(d['hero_h1_words']),
        hero_h1_plain=html.escape(' '.join(d['hero_h1_words'])),
        klap=KLAP, base=base, url=url, site=SITE, alt_href=alt_href,
        product=html.escape(PRODUCT_URL), version=VERSION, redirect=redirect, i18n_json=js,
        legal_href=d['legal_href'],
    )

    def sub(m):
        key = m.group(1)
        if key not in vals:
            raise KeyError(f'texte manquant : {key}')
        return vals[key]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


LEGAL = '''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Hookline</title><meta name="robots" content="noindex">
<link rel="icon" href="{base}assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}assets/style.css?v={version}">
</head>
<body class="plain">
<main class="wrap legal">
<p><a class="brand" href="{home}"><img src="{base}assets/img/favicon.svg" alt="" width="24" height="24">Hookline</a></p>
<h1>{title}</h1>
{body}
</main>
</body>
</html>
'''

LEGAL_FR = '''<p class="fine">Page provisoire : les informations entre crochets sont à compléter avant la mise en ligne publique.</p>
<h2>Éditeur du site</h2>
<p>KM Capital Group — [forme juridique, capital, adresse du siège, numéro RCS / SIREN, numéro de TVA intracommunautaire].<br>Directeur de la publication : [nom].<br>Contact : <a href="https://kmcpg.net">kmcpg.net</a>.</p>
<h2>Hébergement</h2>
<p>GitHub Pages — GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2 id="donnees">Données personnelles</h2>
<p>Ce site ne dépose aucun cookie et n’utilise aucun outil de mesure d’audience. La langue choisie est retenue dans le stockage local du navigateur, sans être transmise. Les polices sont hébergées sur le site même.</p>
<p>Le téléchargement ne demande aucune donnée. L’adresse email saisie dans l’app pour créer votre compte est envoyée à kmcpg.net (KM Capital Group) pour gérer votre licence.</p>
<p>Rapports de plantage : facultatifs et désactivés par défaut. Si vous les activez dans l’app, les rapports techniques d’erreur (version de l’app, système, trace de l’erreur) passent par kmcpg.net puis sont hébergés par Sentry (Functional Software, Inc.) dans l’Union européenne. Ils ne contiennent ni vidéo, ni capture d’écran, ni nom de fichier, ni chemin, ni email, ni nom d’ordinateur. Vous pouvez les désactiver à tout moment dans Réglages > Général. [Durée de conservation, base légale et contact pour exercer vos droits d’accès, de rectification et d’effacement à compléter.]</p>
<h2>Propriété intellectuelle</h2>
<p>Hookline et son logo appartiennent à KM Capital Group. Polices Inter et Inter Tight sous licence SIL Open Font License 1.1.</p>'''

LEGAL_EN = '''<p class="fine">Draft page: the details in brackets must be completed before public launch.</p>
<h2>Publisher</h2>
<p>KM Capital Group — [legal form, share capital, registered address, company number, VAT number].<br>Publication director: [name].<br>Contact: <a href="https://kmcpg.net">kmcpg.net</a>.</p>
<h2>Hosting</h2>
<p>GitHub Pages — GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA.</p>
<h2 id="data">Personal data</h2>
<p>This site sets no cookies and uses no analytics. Your language choice is kept in your browser’s local storage and never sent anywhere. Fonts are hosted on the site itself.</p>
<p>Downloading asks for no data. The email address you enter in the app to create your account is sent to kmcpg.net (KM Capital Group) to manage your license.</p>
<p>Crash reports: optional and off by default. If you turn them on in the app, technical error reports (app version, system, error trace) go through kmcpg.net and are then hosted by Sentry (Functional Software, Inc.) in the European Union. They contain no video, screenshot, file name, path, email or computer name. You can turn them off at any time in Settings > General. [Retention period, legal basis and contact for access, correction and deletion requests to be completed.]</p>
<h2>Intellectual property</h2>
<p>Hookline and its logo belong to KM Capital Group. Inter and Inter Tight fonts under the SIL Open Font License 1.1.</p>'''

NOT_FOUND = '''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page introuvable — Hookline</title><meta name="robots" content="noindex">
<link rel="icon" href="{p}assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}assets/style.css?v={version}">
</head>
<body class="plain">
<main class="wrap nf">
<p class="nf-tc" aria-hidden="true">404</p>
<h1>Ce plan a été coupé au montage.</h1>
<p>La page demandée n’existe pas ou a changé d’adresse.</p>
<p><a class="btn btn-lime" href="{p}">Revenir à l’accueil</a></p>
<p lang="en" class="fine">This shot was cut in the edit: the page doesn’t exist. <a href="{p}en/">Go to the English home page</a>.</p>
</main>
</body>
</html>
'''


def legacy_main():
    tpl = (ROOT / 'scripts/template.html').read_text(encoding='utf-8')
    (ROOT / 'index.html').write_text(render(tpl, FR, '', SITE, 'en/', REDIRECT_FR), encoding='utf-8')
    (ROOT / 'en').mkdir(exist_ok=True)
    (ROOT / 'en/index.html').write_text(render(tpl, EN, '../', SITE + 'en/', '../'), encoding='utf-8')

    for path, lang, title, body, base, home in [
        ('mentions-legales/index.html', 'fr', 'Mentions légales', LEGAL_FR, '../', '../'),
        ('en/legal/index.html', 'en', 'Legal notice', LEGAL_EN, '../../', '../'),
    ]:
        out = ROOT / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(LEGAL.format(lang=lang, title=title, body=body, base=base, home=home, version=VERSION), encoding='utf-8')

    # 404 de GitHub Pages : chemins absolus, car servie à n'importe quelle adresse.
    (ROOT / '404.html').write_text(NOT_FOUND.format(p=BASE_PATH, version=VERSION), encoding='utf-8')

    (ROOT / 'sitemap.xml').write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{SITE}</loc>
    <lastmod>2026-12-18</lastmod>
    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}en/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}"/>
  </url>
  <url>
    <loc>{SITE}en/</loc>
    <lastmod>2026-12-18</lastmod>
    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}en/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}"/>
  </url>
</urlset>
''', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n', encoding='utf-8')
    print('ok')


def main():
    # The original landing is now served by the KMCPG Laravel application.
    # Keep historical sources but never overwrite the legacy redirect pages.
    from build_redirects import main as build_redirects
    return build_redirects()


if __name__ == '__main__':
    main()
