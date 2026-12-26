-- English stays the source for Roblox automatic text capture. This table is scoped to the expedition UI.
local translations=Instance.new("LocalizationTable")
translations.Name="ExpeditionRussian"
translations.SourceLocaleId="en-us"
local ru={
    -- Animals.
    Snail="Улитка",Raptor="Раптор",Camel="Верблюд",Hippo="Бегемот",["Pillow Bunny"]="Зайка-подушка",
    ["Berry Bear"]="Ягодный мишка",["Moon Cat"]="Лунный кот",["Void Dragon"]="Дракон пустоты",["Robo Bee"]="Робопчела",["Robo Rhino"]="Робоносорог",
    ["Star Buddy"]="Звёздочка",Angel="Ангел",Aardvark="Трубкозуб",Scorpion="Скорпион",["Baby Seal"]="Тюленёнок",
    Yeti="Йети",["Winged Lion"]="Крылатый лев",["Holy Lion"]="Святой лев",["Robo Cat"]="Робокот",["Volt Lemur"]="Электролемур",
    ["Lucky Cat"]="Кот удачи",["King Tiger"]="Король-тигр",["Lantern Bat"]="Мышь с фонарём",["Peacock Dog"]="Пёс-павлин",["Demon Knight"]="Рыцарь-демон",
    Octopus="Осьминог",Raccoon="Енот",["Baby Dragon"]="Дракончик",["Jungle Tiger"]="Тигр джунглей",Chicken="Курочка",
    Meerkat="Сурикат",Axolotl="Аксолотль",["Winged Hippo"]="Летающий бегемотик",["Cactus Armadillo"]="Кактусный броненосец",["Yarn Lamb"]="Вязаный ягнёнок",
    ["Button Pig"]="Хрюшка-пуговка",["Patchwork Puppy"]="Лоскутный щенок",["Star Dino"]="Звёздный дино",["Robo Crab"]="Робокраб",["Robo Rex"]="Роборекс",
    ["Furnace Golem"]="Голем-печка",["Mech Titan"]="Мех-титан",["Sun Deer"]="Солнечный олень",Pegasus="Пегас",["Sky Owl"]="Небесная сова",
    ["Sky Shark"]="Небесная акула",Giraffe="Жираф",Bull="Бык",["King Gorilla"]="Король горилл",Porcupine="Дикобраз",
    ["Ice Wolf"]="Ледяной волк",Mammoth="Мамонт",Penguin="Пингвин",["Ice Serpent"]="Ледяной змей",Sphinx="Сфинкс",
    Crane="Журавль",["Sea Horse"]="Морской конёк",Griffin="Грифон",["Cyber Croc"]="Киберкрокодил",["DJ Frog"]="Лягушка-диджей",
    ["Cyber Turtle"]="Киберчерепаха",["Cyber Dragon"]="Кибердракон",Anubis="Анубис",["Emerald Parrot"]="Изумрудный попугай",["Golden Pangolin"]="Золотой панголин",
    ["Obsidian Rex"]="Обсидиановый рекс",Fox="Лисёнок",Sloth="Ленивец",Capybara="Капибара",["Candy Unicorn"]="Конфетный единорог",
    Koala="Коала",Hamster="Хомяк",["Witch Crow"]="Ворона-ведьма",Spider="Паук",Ladybug="Божья коровка",
    ["Steam Boar"]="Паровой кабан",Jellyfish="Медузка",Swan="Лебедь",Zebra="Зебра",Ostrich="Страус",
    Ermine="Горностай",["Polar Bear"]="Белый медведь",["Marble Elephant"]="Мраморный слон",Nautilus="Наутилус",Chameleon="Хамелеон",
    ["Boxing Kangaroo"]="Кенгуру-боксёр",["Golden Koi"]="Золотой карп",["Crystal Beetle"]="Хрустальный жук",["Gingerbread Bear"]="Пряничный мишка",Snowman="Снеговик",
    ["Candy Flamingo"]="Карамельный фламинго",["Christmas Hedgehog"]="Ёлочный ёжик",Nutcracker="Щелкунчик",Reindeer="Северный олень",["Gift Monster"]="Подарок-монстр",
    Krampus="Крампус",["Void Monster"]="Монстр пустоты",["Void Ray"]="Скат пустоты",["Void Mantis"]="Богомол пустоты",["Void Moth"]="Мотылёк пустоты",
    ["Mini Dino King"]="Мини-дино",["Mini Mushroom King"]="Мини-гриб",["Mini Teddy"]="Мини-плюш",["Mini Shadow"]="Мини-тень",["Mini Clock Bunny"]="Мини-часовик",
    ["Mini Star Whale"]="Мини-кит",["Mini Scarab"]="Мини-скарабей",["Mini Ice Yeti"]="Мини-йети",["Mini Royal Lion"]="Мини-лев",["Mini Volt Fox"]="Мини-вольт",
    ["Mini Jade Elephant"]="Мини-слон",["Mini Lava Mammoth"]="Мини-мамонт",["Feathered Serpent"]="Пернатый змей",Genie="Джинн",["Evil Puppet"]="Злая марионетка",
    ["Grim Reaper"]="Мрачный жнец",["Time Oracle"]="Оракул времени",Seraph="Серафим",["Totem Spirit"]="Дух тотема",["Ice Queen"]="Ледяная королева",
    Hydra="Гидра",["Neon Samurai"]="Неоновый самурай",["Golden Dragon"]="Золотой дракон",Medusa="Медуза Горгона",["Lava Lizard"]="Лавовый ящер",
    ["Lava Snake"]="Лавовая змея",["Fire Monkey"]="Огненная обезьянка",["Lava Golem"]="Лавовый голем",["Lava Wolf"]="Лавовый волк",["Fire Horse"]="Огненный конь",
    Phoenix="Феникс",["Fire Dragon"]="Огненный дракон",
    Gift="Подарок",Index="Атлас",Shop="Магазин",Ranch="Ранчо",["7-Day Rewards"]="Награды за 7 дней",
    Drills="Буры",Trails="Следы",Settings="Настройки",Speed="Скорость",
    ["Auto drill"]="Автобурение",["Slow mode"]="Медленный бег",Effects="Эффекты",Full="Все",Low="Меньше",On="Вкл.",Off="Выкл.",
    Rune="Руна",Music="Музыка",Choose="Выбрать",Bedrock="Скала",Overdrive="Форсаж",Tailwind="Попутный ветер",Harvest="Урожай",["Fault Line"]="Разлом",
    ["+30% damage • Echo every 4th hit"]="+30% урона • Эхо каждый 4-й удар",["+20% drill rate"]="+20% к частоте бурения",
    ["+3 run speed"]="+3 к скорости бега",["+35% income"]="+35% к доходу",["+15% critical hits"]="+15% к шансу крита",
    ["+8 pp mutation luck"]="+8 п. п. к шансу мутации",["{rune:translate} activated!"]="Руна «{rune:translate}» активна!",
    ["LUCKY!"]="УДАЧА!",["SUPER LUCKY!"]="СУПЕРУДАЧА!",["MEGA LUCK!"]="МЕГАУДАЧА!",["ULTRA LUCK!"]="УЛЬТРАУДАЧА!",
    ["INCREDIBLE!"]="НЕВЕРОЯТНО!",["JACKPOT!"]="ДЖЕКПОТ!",["Pack full • Select a pet to swap"]="Рюкзак полон. Выбери питомца для замены",
    ["Released  +${n}"]="Отпущен  +${n}",["{zone:translate}  •  A ×{n} egg has spawned!"]="{zone:translate}  •  Появилось яйцо ×{n}!",
    ["Global top 20"]="Мировой топ-20",["Global unavailable"]="Рейтинг недоступен",
    ["Hold to drill"]="Удерживай для бурения",["Pick up"]="Поднять",["Pet animal"]="Погладить",["Place animal"]="Разместить",
    ["[X]  Hold to drill"]="[X]  Удерживай для бурения",["[X]  Pick up"]="[X]  Поднять",["[X]  Pet animal"]="[X]  Погладить",["[X]  Place animal"]="[X]  Разместить",
    ["[E]  Hold to drill"]="[E]  Удерживай для бурения",["[E]  Pick up"]="[E]  Поднять",["[E]  Pet animal"]="[E]  Погладить",
    ["[E]  Place animal"]="[E]  Разместить",["ESCAPE!"]="БЕГИ!",["Choose a Rune"]="Выбери руну",
    ["{n} / {goal}  Speed"]="{n} / {goal}  Скорость",["{n} / {goal} found"]="Найдено {n} / {goal}",
    ["{n} slots"]="Места: {n}",["+{n} Speed"]="+{n} к скорости",
    ["Lv {n}  •  {s} slots"]="Ур. {n}  •  Места: {s}",["Lv {n}  •  +{s} Speed"]="Ур. {n}  •  +{s} к скорости",
    ["{a} slots  →  {b} slots"]="Места: {a}  →  {b}",["+{a} Speed  →  +{b} Speed"]="Скорость: +{a}  →  +{b}",
    ["RANCH LV {n}"]="РАНЧО УР. {n}",["{n} pet slots"]="Мест для питомцев: {n}",
    ["CRIT -{n}!"]="КРИТ -{n}!",["ECHO -{n}"]="ЭХО -{n}",Luck="Удача",
    ["Upgrade Ranch"]="Улучшить ранчо",["Upgrade Treadmill"]="Улучшить дорожку",MAX="МАКС.",
    ["New pet added to the Index!"]="Новый питомец добавлен в Индекс!",
    ["NEW DISCOVERY"]="НОВОЕ ОТКРЫТИЕ",["NEW DRILL UNLOCKED!"]="ДОСТУПЕН НОВЫЙ БУР!",["NEW TRAIL UNLOCKED!"]="ДОСТУПЕН НОВЫЙ СЛЕД!",
    ["Drill upgraded!"]="Бур улучшен!",["Trail upgraded!"]="След улучшен!",["Drill equipped!"]="Бур выбран!",
    ["Trail equipped!"]="След выбран!",["Ranch upgraded!"]="Ранчо улучшено!",["Treadmill upgraded!"]="Дорожка улучшена!",
    ["Collection  +${cash}  +{n} Speed"]="Коллекция  +${cash}  +{n} к скорости",["Collection  +${cash}"]="Коллекция  +${cash}",
    ["Move closer to your upgrade sign"]="Подойди ближе к табличке улучшения",["Need ${n} more"]="Не хватает ${n}",
    ["Secured!  Take your animal home"]="Спасён! Отнеси питомца домой",["Ranch updated"]="Ранчо обновлено",
    ["Caught!  Your animal is where you dropped it"]="Пойман! Питомец остался там, где ты его уронил",
    ["{zone:translate}  •  An anomaly stone has appeared!"]="{zone:translate}  •  Появился аномальный камень!",
    ["Choose an open spot on your ranch"]="Выбери свободное место на ранчо",
    ["HOLD"]="ДЕРЖИ",["DRILL"]="БУРИ",
    ["Pack full • Place or trade in a pet"]="Рюкзак полон. Размести или продай питомца",
    ["New resident!  +${n}/s"]="Новый житель!  +${n}/с",["Sold  +${n}"]="Продано  +${n}",
    ["${n}/s"]="${n}/с",
    ["Best earners placed • {n} in pack"]="Лучшие на ранчо. В рюкзаке: {n}",
    ["YOU CAN NOW BUY"]="МОЖНО КУПИТЬ",BUY="КУПИТЬ",["Return to the plaza to buy"]="Вернись на площадь для покупки",
    ["{item:translate} Drill"]="Бур «{item:translate}»",["{item:translate} Trail"]="След «{item:translate}»",
    ["Unlock {name:translate} first"]="Сначала открой «{name:translate}»",NEXT="ДАЛЕЕ",Equipped="Выбрано",Equip="Выбрать",
    ["{n} DMG"]="Урон {n}",["×{n} Gain"]="Рост ×{n}",["x{n} damage"]="Урон ×{n}",["{n}x vs now"]="В {n} раза лучше",
    ["Visit your own ranch to upgrade"]="Улучшения доступны на твоём ранчо",["Return safely before making changes"]="Сначала вернись в безопасную зону",
    ["Recommended Speed:"]="Нужная скорость",any="любая",["{n} SPEED!"]="СКОРОСТЬ {n}!",
    ["{zone:translate} unlocked!"]="Открыт биом {zone:translate}!",
    ["Limited pets"]="Особые питомцы",Limited="Особые",["Pick a card"]="Выбери карточку",Undiscovered="Не найден",
    Biome="Биом",Variants="Мутации",Income="Доход",Hint="Совет",["Drill eggs there"]="Бури яйца в этом биоме",
    ["Claim Rewards"]="Забрать награды",
    ["Variants found"]="Найдены мутации",["No variants yet"]="Мутации не найдены",Locked="Закрыто",Claimed="Получено",
    ["Mystery guest"]="Тайный гость",["Claim ${n}"]="Получить ${n}",["{name:translate}  •  Limited"]="{name:translate}  •  Особый",
    MONEY="ДЕНЬГИ",SPEED="СКОРОСТЬ",PLAYTIME="ВРЕМЯ В ИГРЕ",["Loading…"]="Загрузка…",["YOU   @{user}"]="ВЫ   @{user}",
    ["Drill it!"]="Бури!",["Grab it!"]="Хватай!",["RUN!"]="БЕГИ!",["Place it!"]="Размести!",["Collect cash"]="Копи деньги",
    ["Buy treadmill"]="Купи дорожку",["Run!"]="Беги!",["Upgrade drill"]="Улучши бур",["Visit Trail Shop"]="Загляни в магазин следов",["You're ready!"]="Всё готово!",
    ["Drill upgrade available"]="Доступен новый бур",["Trail available"]="Доступен новый след",
    ["Treadmill upgrade available"]="Можно улучшить дорожку",["Ranch upgrade available"]="Можно улучшить ранчо",
    ["Upgrades available"]="Доступны улучшения",
    ["Buy Treadmill"]="Купить дорожку",Drop="Бросить",
    ["Cross the red line • Find an egg!"]="Пересеки красную линию и найди яйцо!",
    ["RUN!  Cross the red line!"]="БЕГИ ЗА КРАСНУЮ ЛИНИЮ!",["Select the drill to excavate"]="Выбери бур для раскопок",
    ["Bring {pet:translate} to your ranch"]="На ранчо с питомцем «{pet:translate}»",
    ["Ranch full • Upgrade at the sign or swap"]="Ранчо заполнено. Улучши его или замени питомца",
    ["Face an open spot to place"]="Повернись к свободному месту",["Choose a clear spot inside your ranch"]="Выбери свободное место на ранчо",
    ["Click to place here"]="Нажми, чтобы разместить здесь",["Tap to place here"]="Коснись, чтобы разместить здесь",
    ["Tap an open spot on your lawn"]="Коснись свободного места на газоне",["Click an open spot on your lawn"]="Нажми на свободное место на газоне",
    ["Jump to leave the treadmill"]="Прыгни, чтобы сойти с дорожки",
    ["{name:translate} drill  •  ${cost}  |  Train for speed"]="Бур «{name:translate}»  •  ${cost}  |  Повышай скорость",
    ["Check the ×50 / ×100 egg timer!"]="Проверь таймер яиц ×50 / ×100!",
    ["Primal Jungle"]="Древние джунгли",Oasis="Оазис",["Plush World"]="Плюшевый мир",["Cursed Lands"]="Проклятые земли",
    ["Monster Factory"]="Фабрика монстров",["Celestial Kingdom"]="Небесное царство",["Sunbaked Savanna"]="Жаркая саванна",
    ["Frostpine Hollow"]="Морозная долина",["Marble Sanctum"]="Мраморный храм",["Neon Circuit"]="Неоновый контур",
    ["Gilded Vault"]="Сокровищница",["Volcanic Ascent"]="Вулканический склон",
    Bumble="Шмель",Surge="Импульс",Vortex="Вихрь",Solar="Солнце",Pulsar="Пульсар",Fang="Клык",Blizzard="Метель",
    Nova="Вспышка",Tempest="Буря",Meteor="Метеор",Quasar="Квазар",Mirage="Мираж",Rime="Иней",Halo="Ореол",Voltage="Напряжение",Midas="Мидас",
    ["×{n} Speed"]="×{n} Скорость",
    ["White Trail"]="Белый след",
    ["Green Trail"]="Зелёный след",
    ["Blue Trail"]="Синий след",
    ["Purple Trail"]="Фиолетовый след",
    ["Gold Trail"]="Золотой след",
    ["Red Trail"]="Красный след",
    ["Rainbow Trail"]="Радужный след",
    ["Laser Trail"]="Лазерный след",
    ["Secret Trail"]="Секретный след",
    ["Cosmic Trail"]="Космический след",
    ["Wind Trail"]="След ветра",
    ["Omega Trail"]="След Омеги",
    ["Venom Trail"]="След яда",
    ["Toxic Trail"]="Токсичный след",
    ["Ice Trail"]="Ледяной след",
    ["Flower Trail"]="Цветочный след",
    ["Ice Glass Trail"]="Ледяное стекло",
    ["Aurora Trail"]="След Авроры",
    ["Amber Trail"]="Янтарный след",
    ["Meteor Trail"]="След метеора",
    Common="Обычный",Uncommon="Необычный",Rare="Редкий",Epic="Эпический",Legendary="Легендарный",
    Mythical="Мифический",Divine="Божественный",Celestial="Небесный",Secret="Секретный",Exotic="Экзотический",
    Singularity="Сингулярность",Sakura="Сакура",Ethereal="Эфирный",Absolute="Абсолютный",Prismatic="Призматический",
    Small="Маленький",Normal="Обычный",Big="Большой",Large="Крупный",Huge="Огромный",Giant="Гигантский",
    Titanic="Титанический",["Extra Giant"]="Сверхгигантский",Golden="Золотой",Crystal="Кристальный",
    Rainbow="Радужный",Frozen="Ледяной",Infernal="Адский",Shadow="Теневой",
    Chickpea="Горошек",["Moss Bunny"]="Моховой кролик",["Mini Rex"]="Мини-рекс",Fennec="Фенек",
    ["Sand Wyrm"]="Песчаный змей",["Sun Lion"]="Солнечный лев",["Ice Puffin"]="Ледяной тупик",
    ["Aurora Wolf"]="Полярный волк",["Frost Drake"]="Морозный дракон",["Emerald Stag"]="Изумрудный олень",
    ["Nova Owl"]="Звёздная сова",["Cloud Sheep"]="Облачная овечка",["Dune Hyena"]="Гиена дюн",["Snow Panda"]="Снежная панда",
    
    
    Eclipse="Затмение",
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    -- Winter update: tiers, mutations and events.
    Astral="Астральный",Event="Событие",Guardian="Страж",Void="Пустотный",Christmas="Новогодний",
    ["Golden Rush"]="Золотая лихорадка",["Titan Invasion"]="Вторжение титанов",["Mutation Storm"]="Шторм мутаций",
    ["Meteor Shower"]="Метеоритный дождь",["Guardian Hunt"]="Охота на стражей",["Void Eclipse"]="Затмение пустоты",
    ["Christmas Rush"]="Новогодний переполох",
    ["x2 income • Golden stones"]="Доход ×2 • Золотые камни",["Titan stones hatch giants"]="Из камней титанов выходят гиганты",
    ["Mutations are far more likely"]="Мутации намного чаще",["Meteor stones drop two animals"]="Два питомца из метеоритных камней",
    ["5% to hatch a guardian"]="Шанс 5% на стража",["Void stones • Void animals"]="Камни и питомцы пустоты",
    ["Gift stones • 8 festive animals"]="Камни-подарки • 8 праздничных питомцев",
    ["Next event"]="Скоро событие",["Get ready!"]="Приготовься!",
    -- Index bonus pages.
    Secrets="Секреты",Guardians="Стражи",["Event pets"]="Событийные",["Bonus  •  Not needed for the index"]="Бонус  •  Не требуется для атласа",
    ["Crack gift stones"]="Бури камни-подарки",["Crack Void stones"]="Бури камни пустоты",["Join Guardian Hunt"]="Приди на охоту на стражей",
    ["Find an anomaly stone"]="Найди аномальный камень",["Grows by biome"]="Зависит от биома",
    -- Achievements and their titles.
    Achievements="Достижения",["{n} / {goal} unlocked"]="Открыто {n} / {goal}",["Equip title"]="Надеть титул",Remove="Снять",
    ["Field Notes"]="Полевые заметки",["Discover 10 species"]="Открой 10 видов",Collector="Коллекционер",
    ["Growing Family"]="Большая семья",["Discover 30 species"]="Открой 30 видов",Zookeeper="Смотритель",
    ["Living Atlas"]="Живой атлас",["Discover every biome species"]="Открой все виды из биомов",
    ["Full Spectrum Find"]="Весь спектр",["Discover a Prismatic species"]="Открой призматический вид",["Prismatic Eye"]="Призматический взор",
    ["Hidden Truth"]="Скрытая правда",["Rescue a Secret animal"]="Спаси секретного питомца",["Secret Keeper"]="Хранитель тайн",
    ["Anomaly Archive"]="Архив аномалий",["Discover 6 Secret species"]="Открой 6 секретных видов",["Anomaly Hunter"]="Охотник за аномалиями",
    ["Eyes Closed"]="С закрытыми глазами",["Rescue Medusa"]="Спаси Медузу Горгону",["Gorgon Tamer"]="Укротитель Горгоны",
    ["Something Odd"]="Что-то не так",["Rescue a mutated animal"]="Спаси питомца с мутацией",Mutant="Мутант",
    ["Gene Library"]="Библиотека генов",["Find all 8 natural mutations"]="Найди все 8 природных мутаций",Geneticist="Генетик",
    ["Into the Void"]="В пустоту",["Find a Void mutation"]="Найди пустотную мутацию",Voidwalker="Странник пустоты",
    ["Festive Spirit"]="Дух праздника",["Find a Christmas mutation"]="Найди новогоднюю мутацию",["Merry Mutant"]="Праздничный мутант",
    ["Big Friend"]="Большой друг",["Rescue a giant animal"]="Спаси гиганта",["Giant Tamer"]="Укротитель гигантов",
    ["Off the Scale"]="За гранью",["Rescue an Extra Giant animal"]="Спаси сверхгиганта",Colossus="Колосс",
    ["Titan Herd"]="Стадо титанов",["Rescue 10 giant animals"]="Спаси 10 гигантов",["Titan Rancher"]="Хозяин титанов",
    ["Out There"]="В путь",["Reach the 4th biome"]="Доберись до 4-го биома",Explorer="Исследователь",
    ["Far Horizon"]="Дальний горизонт",["Reach the 8th biome"]="Доберись до 8-го биома",Pathfinder="Первопроходец",
    ["Edge of the World"]="Край света",["Reach the 12th biome"]="Доберись до 12-го биома",["Summit Legend"]="Легенда вершины",
    ["Small but Fierce"]="Мал, да удал",["Rescue a collectible guardian"]="Спаси коллекционного стража",["Guardian Friend"]="Друг стражей",
    ["Council of Twelve"]="Совет двенадцати",["Discover all 12 collectible guardians"]="Открой всех 12 коллекционных стражей",["High Warden"]="Верховный страж",
    ["Party Time"]="Время веселья",["Join your first event"]="Прими участие в событии",["Party Starter"]="Душа компании",
    ["Never Miss One"]="Ничего не пропустить",["Join 6 different events"]="Прими участие в 6 разных событиях",["Event Hero"]="Герой событий",
    ["Shell Breaker"]="Скорлупа вдребезги",["Crack 100 eggs"]="Разбей 100 яиц",["Egg Cracker"]="Гроза яиц",
    ["Egg Machine"]="Яичная машина",["Crack 2000 eggs"]="Разбей 2000 яиц",["Shell Shocker"]="Властелин скорлупы",
    ["Two of a Kind"]="Два сапога пара",["Crack 10 Meteor stones"]="Разбей 10 метеоритных камней",["Double Trouble"]="Двойная беда",
    Overcharged="Сверхзаряд",["Crack 5 scheduled ×50 or ×100 eggs"]="Разбей 5 яиц ×50 или ×100 по расписанию",Powerhouse="Энергоблок",
    ["Winter Wonderland"]="Зимняя сказка",["Collect all 8 Christmas animals"]="Собери всех 8 новогодних питомцев",["Winter Legend"]="Зимняя легенда",
}
for source,value in ru do translations:SetEntryValue("",source,"","ru",value) end
return translations
