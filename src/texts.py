# All the words of the app in three languages: English, Persian, French.

# to add a language: add it here, then add its text next to 'en' in every entry below
# (a missing text falls back to English)
LANGUAGES = [('English', 'en'), ('فارسی', 'fa'), ('Français', 'fr')]
RTL_LANGUAGES = ['fa']

CATEGORIES = {
    'persian': {'en': 'Persian', 'fa': 'ایرانی', 'fr': 'Persan'},
    'british': {'en': 'British', 'fa': 'بریتانیایی', 'fr': 'Britannique'},
    'italian': {'en': 'Italian', 'fa': 'ایتالیایی', 'fr': 'Italien'},
    'ancient': {'en': 'Egyptian & Greek', 'fa': 'مصری و یونانی', 'fr': 'Égyptien et grec'},
    'impressionist': {'en': 'Japonism & Impressionism', 'fa': 'ژاپونیسم و امپرسیونیسم', 'fr': 'Japonisme et impressionnisme'},
    'modern': {'en': 'Modern', 'fa': 'مدرن', 'fr': 'Moderne'},
}

STORIES = {
    'miniature': {
        'en': 'Persian miniature: small, very detailed paintings for books of poetry and history, with flat bright colours, fine lines and gold.',
        'fa': 'نگارگری ایرانی: نقاشی‌های کوچک و پرجزئیات برای کتاب‌های شعر و تاریخ، با رنگ‌های تخت و درخشان، خطوط ظریف و طلا.',
        'fr': 'Miniature persane : petites peintures très détaillées pour les livres de poésie et d\'histoire, aux couleurs vives, aux lignes fines et à l\'or.'},
    'tile': {
        'en': 'Persian tilework: glazed tiles in turquoise, cobalt and gold that cover domes and walls.',
        'fa': 'کاشی‌کاری ایرانی: کاشی‌های لعابی فیروزه‌ای، لاجوردی و طلایی که گنبدها و دیوارها را می‌پوشانند.',
        'fr': 'Céramique persane : carreaux émaillés turquoise, cobalt et or qui couvrent coupoles et murs.'},
    'carpet': {
        'en': 'Persian carpet: hand-knotted wool and silk with a central medallion, flowers and rich borders.',
        'fa': 'فرش ایرانی: پشم و ابریشم دست‌باف با ترنج میانی، گل‌ها و حاشیه‌های پرنقش.',
        'fr': 'Tapis persan : laine et soie nouées à la main, avec médaillon central, fleurs et riches bordures.'},
    'british': {
        'en': 'British art: Turner\'s light and storms, Constable\'s countryside and William Morris\'s patterns, all in London museums.',
        'fa': 'هنر بریتانیا: نور و طوفان ترنر، روستای کانستبل و نقش‌های ویلیام موریس؛ همه در موزه‌های لندن.',
        'fr': 'Art britannique : la lumière de Turner, la campagne de Constable et les motifs de William Morris, tous dans des musées londoniens.'},
    'italian': {
        'en': 'Italian art: Renaissance painting, Venetian views and Byzantine gold mosaics.',
        'fa': 'هنر ایتالیا: نقاشی رنسانس، منظره‌های ونیز و موزاییک‌های طلایی بیزانسی.',
        'fr': 'Art italien : peinture de la Renaissance, vues de Venise et mosaïques byzantines dorées.'},
    'ancient': {
        'en': 'Ancient art: Egyptian tomb paintings and papyri (British Museum) and Greek black-figure vases.',
        'fa': 'هنر باستان: نقاشی‌های مقبره و پاپیروس‌های مصری (موزه‌ی بریتانیا) و گلدان‌های سیاه‌نقش یونانی.',
        'fr': 'Art antique : peintures de tombes et papyrus égyptiens (British Museum) et vases grecs à figures noires.'},
    'impressionist': {
        'en': 'Impressionism and Japanese prints: light, colour and bold waves.',
        'fa': 'امپرسیونیسم و چاپ ژاپنی: نور، رنگ و موج‌های پرقدرت.',
        'fr': 'Impressionnisme et estampes japonaises : lumière, couleur et vagues audacieuses.'},
    'modern': {
        'en': 'Modern art: strong feelings and pure colour and shape.',
        'fa': 'هنر مدرن: احساس‌های قوی و رنگ و فرم خالص.',
        'fr': 'Art moderne : émotions fortes, couleur et forme pures.'},
}

T = {
    'subtitle': {
        'en': 'Your photo, painted like a Persian miniature, a Turner sky or an Egyptian tomb. Old photos, cleaned and brought back to life.',
        'fa': 'عکس شما به سبک نگارگری ایرانی، آسمان ترنر یا نقاشی مقبره‌های مصر. عکس‌های قدیمی، تمیز و دوباره زنده.',
        'fr': 'Votre photo peinte comme une miniature persane, un ciel de Turner ou une tombe égyptienne. Les vieilles photos, nettoyées et ramenées à la vie.'},
    'kicker': {'en': 'iWISE 2026 · Neural Style Transfer', 'fa': 'iWISE 2026 · انتقال سبک عصبی', 'fr': 'iWISE 2026 · Transfert de style neuronal'},
    'title': {'en': 'Heritage Museum', 'fa': 'موزه‌ی میراث', 'fr': 'Musée du Patrimoine'},
    'tab_gallery': {'en': 'The Gallery', 'fa': 'گالری', 'fr': 'La Galerie'},
    'tab_old': {'en': 'Old Photos', 'fa': 'عکس‌های قدیمی', 'fr': 'Vieilles photos'},
    'tab_live': {'en': 'Live Mirror', 'fa': 'آینه‌ی زنده', 'fr': 'Miroir en direct'},
    'step_style': {'en': 'Choose a style', 'fa': 'یک سبک انتخاب کنید', 'fr': 'Choisissez un style'},
    'step_photo': {'en': 'Your photo', 'fa': 'عکس شما', 'fr': 'Votre photo'},
    'step_result': {'en': 'Your painting', 'fa': 'نقاشی شما', 'fr': 'Votre tableau'},
    'photo_label': {'en': 'Upload or take a photo', 'fa': 'عکس را آپلود کنید یا بگیرید', 'fr': 'Importez ou prenez une photo'},
    'samples': {'en': 'or click one of ours', 'fa': 'یا روی یکی از عکس‌های ما کلیک کنید', 'fr': 'ou cliquez sur une des nôtres'},
    'strength': {'en': 'Style strength', 'fa': 'شدت سبک', 'fr': 'Intensité du style'},
    'protect': {'en': 'Protect people (faces stay lighter)', 'fa': 'محافظت از آدم‌ها (صورت ملایم‌تر می‌ماند)', 'fr': 'Protéger les personnes (visages plus légers)'},
    'paint': {'en': 'Paint it', 'fa': 'نقاشی کن', 'fr': 'Peindre'},
    'slider': {'en': 'Drag the line: photo | painting', 'fa': 'خط را بکشید: عکس | نقاشی', 'fr': 'Glissez la ligne : photo | tableau'},
    'souvenir': {'en': 'Your souvenir', 'fa': 'یادگاری شما', 'fr': 'Votre souvenir'},
    'download': {'en': 'Download', 'fa': 'دانلود', 'fr': 'Télécharger'},
    'chosen': {'en': 'Chosen painting', 'fa': 'نقاشی انتخاب‌شده', 'fr': 'Tableau choisi'},
    'empty_note': {'en': 'The curator\'s note appears here after painting.', 'fa': 'یادداشت کیوریتور بعد از نقاشی اینجا می‌آید.', 'fr': 'La note du conservateur apparaît ici après la peinture.'},
    'curator': {'en': 'Curator\'s note', 'fa': 'یادداشت کیوریتور', 'fr': 'Note du conservateur'},
    'outlines': {'en': 'Outlines kept', 'fa': 'خطوط حفظ‌شده', 'fr': 'Contours conservés'},
    'objects': {'en': 'Objects still recognised', 'fa': 'اشیای هنوز شناخته‌شده', 'fr': 'Objets encore reconnus'},
    'looks': {'en': 'Looks like your photo', 'fa': 'شباهت به عکس شما', 'fr': 'Ressemble à votre photo'},
    'reached': {'en': 'Style reached', 'fa': 'رسیدن به سبک', 'fr': 'Style atteint'},
    'nothing_invented': {'en': 'Nothing was invented', 'fa': 'چیزی اختراع نشد', 'fr': 'Rien n\'a été inventé'},
    'invented': {'en': 'invented object(s)', 'fa': 'شیء ساختگی', 'fr': 'objet(s) inventé(s)'},
    'painted_in': {'en': 'Painted in {s} s', 'fa': 'نقاشی در {s} ثانیه', 'fr': 'Peint en {s} s'},
    'need_photo': {'en': 'Please choose or upload a photo first.', 'fa': 'لطفاً اول یک عکس انتخاب یا آپلود کنید.', 'fr': 'Choisissez ou importez d\'abord une photo.'},
    'old_kicker': {'en': 'The Restoration Room', 'fa': 'اتاق بازسازی', 'fr': 'La salle de restauration'},
    'old_title': {'en': 'Bring an old photo back to life', 'fa': 'یک عکس قدیمی را زنده کنید', 'fr': 'Redonnez vie à une vieille photo'},
    'old_story': {
        'en': 'We repair cracks, remove noise and bring back the contrast. Then you can stop there, add colour, or paint it in a heritage style.',
        'fa': 'ترک‌ها را ترمیم، نویز را پاک و کنتراست را برمی‌گردانیم. بعد می‌توانید همان‌جا بمانید، رنگ اضافه کنید یا آن را به سبک میراثی نقاشی کنید.',
        'fr': 'Nous réparons les fissures, retirons le bruit et rendons le contraste. Ensuite : s\'arrêter là, ajouter la couleur ou peindre dans un style du patrimoine.'},
    'step_old': {'en': 'An old photo', 'fa': 'یک عکس قدیمی', 'fr': 'Une vieille photo'},
    'old_samples': {'en': 'or click one: London, Istanbul, Cairo, Paris and Qajar Iran', 'fa': 'یا روی یکی کلیک کنید: لندن، استانبول، قاهره، پاریس و ایران قاجار', 'fr': 'ou cliquez sur une photo : Londres, Istanbul, Le Caire, Paris et l\'Iran qadjar'},
    'step_what': {'en': 'What should we do?', 'fa': 'چه کاری انجام دهیم؟', 'fr': 'Que faire ?'},
    'repair': {'en': 'Repair cracks and scratches (only for damaged photos)', 'fa': 'ترمیم ترک و خراش (فقط برای عکس‌های آسیب‌دیده)', 'fr': 'Réparer fissures et rayures (photos abîmées uniquement)'},
    'mode_restore': {'en': 'Restore only', 'fa': 'فقط بازسازی', 'fr': 'Restaurer seulement'},
    'mode_colorize': {'en': 'Restore and colorize', 'fa': 'بازسازی و رنگی کردن', 'fr': 'Restaurer et coloriser'},
    'mode_paint': {'en': 'Restore and paint', 'fa': 'بازسازی و نقاشی', 'fr': 'Restaurer et peindre'},
    'colour_strength': {'en': 'Colour strength (0 = black and white)', 'fa': 'شدت رنگ (۰ = سیاه‌وسفید)', 'fr': 'Intensité des couleurs (0 = noir et blanc)'},
    'paint_like': {'en': 'Paint it like', 'fa': 'به سبک', 'fr': 'Peindre comme'},
    'bring': {'en': 'Bring it back to life', 'fa': 'زنده‌اش کن', 'fr': 'Redonner vie'},
    'step_before_after': {'en': 'Before and after', 'fa': 'قبل و بعد', 'fr': 'Avant et après'},
    'old_slider': {'en': 'Drag the line: old | restored', 'fa': 'خط را بکشید: قدیمی | بازسازی‌شده', 'fr': 'Glissez la ligne : ancienne | restaurée'},
    'restorer': {'en': 'Restorer\'s note', 'fa': 'یادداشت بازسازی', 'fr': 'Note du restaurateur'},
    'empty_restore': {'en': 'The restorer\'s note appears here.', 'fa': 'یادداشت بازسازی اینجا می‌آید.', 'fr': 'La note du restaurateur apparaît ici.'},
    'contrast_before': {'en': 'Contrast before', 'fa': 'کنتراست قبل', 'fr': 'Contraste avant'},
    'contrast_after': {'en': 'Contrast after', 'fa': 'کنتراست بعد', 'fr': 'Contraste après'},
    'cracks_done': {'en': 'Cracks repaired', 'fa': 'ترک‌ها ترمیم شد', 'fr': 'Fissures réparées'},
    'shapes_kept': {'en': 'Shapes kept (light unchanged)', 'fa': 'حفظ شکل‌ها (روشنایی بدون تغییر)', 'fr': 'Formes conservées (lumière inchangée)'},
    'only_colour': {'en': 'Only colour was added', 'fa': 'فقط رنگ اضافه شد', 'fr': 'Seule la couleur a été ajoutée'},
    'guess': {'en': 'The colours are the AI\'s best guess, not the real colours of that day', 'fa': 'رنگ‌ها بهترین حدس هوش مصنوعی‌اند، نه رنگ واقعی آن روز', 'fr': 'Les couleurs sont une estimation de l\'IA, pas les vraies couleurs de ce jour-là'},
    'own_colours': {'en': 'This photo already has colours: we kept its real colours and made them stronger', 'fa': 'این عکس از قبل رنگی است: رنگ‌های واقعی‌اش را نگه داشتیم و پررنگ‌تر کردیم', 'fr': 'Cette photo a déjà des couleurs : nous les avons gardées et renforcées'},
    'cleaned_painted': {'en': 'Cleaned first, then painted like', 'fa': 'اول تمیز شد، بعد نقاشی به سبک', 'fr': 'Nettoyée, puis peinte comme'},
    'only_cleaned': {'en': 'Nothing invented: only cleaned', 'fa': 'چیزی اختراع نشد: فقط تمیز شد', 'fr': 'Rien d\'inventé : seulement nettoyée'},
    'done_in': {'en': 'Done in {s} s', 'fa': 'انجام شد در {s} ثانیه', 'fr': 'Terminé en {s} s'},
    'photo': {'en': 'Photo', 'fa': 'عکس', 'fr': 'Photo'},
    'painting': {'en': 'Painting', 'fa': 'نقاشی', 'fr': 'Tableau'},
    'before': {'en': 'Before', 'fa': 'قبل', 'fr': 'Avant'},
    'after': {'en': 'After', 'fa': 'بعد', 'fr': 'Après'},
    'wait_paint': {'en': 'Choose a style and a photo, then press "Paint it". Your painting appears here.', 'fa': 'یک سبک و یک عکس انتخاب کنید و «نقاشی کن» را بزنید. نقاشی شما اینجا نمایش داده می‌شود.', 'fr': 'Choisissez un style et une photo, puis cliquez sur « Peindre ». Votre tableau apparaît ici.'},
    'wait_old': {'en': 'Choose an old photo, then press "Bring it back to life". Before and after appear here.', 'fa': 'یک عکس قدیمی انتخاب کنید و «زنده‌اش کن» را بزنید. قبل و بعد اینجا نمایش داده می‌شود.', 'fr': 'Choisissez une vieille photo, puis cliquez sur « Redonner vie ». L\'avant et l\'après apparaissent ici.'},
    'bad_shape': {'en': 'This photo is too thin and long. Please crop it or choose another photo.', 'fa': 'این عکس خیلی باریک و دراز است. لطفاً آن را برش دهید یا عکس دیگری انتخاب کنید.', 'fr': 'Cette photo est trop fine et allongée. Recadrez-la ou choisissez-en une autre.'},
    'live_kicker': {'en': 'Live', 'fa': 'زنده', 'fr': 'En direct'},
    'live_title': {'en': 'See yourself as a painting', 'fa': 'خودتان را به شکل یک نقاشی ببینید', 'fr': 'Voyez-vous en tableau'},
    'live_story': {'en': 'Turn on the webcam and choose a style. Every frame is painted in real time.', 'fa': 'وبکم را روشن کنید و یک سبک انتخاب کنید. هر فریم همان لحظه نقاشی می‌شود.', 'fr': 'Allumez la webcam et choisissez un style. Chaque image est peinte en temps réel.'},
    'style': {'en': 'Style', 'fa': 'سبک', 'fr': 'Style'},
    'webcam': {'en': 'Webcam', 'fa': 'وبکم', 'fr': 'Webcam'},
    'live_painting': {'en': 'Live painting', 'fa': 'نقاشی زنده', 'fr': 'Peinture en direct'},
}


def pick(texts, lang):
    return texts.get(lang, texts['en'])


def tr(key, lang):
    return pick(T[key], lang)
