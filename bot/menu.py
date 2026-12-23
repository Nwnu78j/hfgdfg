"""Pure, testable menu presentation; access decisions use User.allowed only."""

from dataclasses import dataclass
from pathlib import Path

from config import Settings
from database.repository import User
from other.links import partner_link


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'other' / 'assets'


def banner_for(page: str, lang: str) -> Path:
    if lang == 'ru':
        return ROOT / (
            'hello.jpg' if page == 'menu' else 'hel.jpg'
        )
    return ASSETS / f'{page}_en.jpg'


@dataclass(frozen=True)
class Screen:
    text: str
    rows: list[list[dict]]
    banner: Path | None = None


COPY = {
    'ru': dict(
        menu='Главное меню:',
        registration='📱 Регистрация',
        instruction='📚 Инструкция',
        language='🌐 Выбрать язык',
        open='⚜️ ОТКРЫТЬ MINI APP ⚜️',
        back='🔙 Вернуться в главное меню',

        pending="""⚠️ Ошибка: Регистрация не пройдена!

✦ Завершите регистрацию по персональной ссылке.

• После подтверждения регистрации вам автоматически придёт уведомление в бота.""",

        registered="""✅ Регистрация успешно подтверждена!

Теперь вам доступен Mini App.""",

        blocked='⛔ Доступ отозван. Обратитесь в поддержку.',

        register='📱 🔶 Зарегистрироваться',
        check='🔄 Проверить статус',
        promo='Промокод:',

        guide="""🤖Бот основан и обучен на кластерной нейронной сети OpenAI!
⚜️Для обучения бота было сыграно 🎰30,000 игр.

В настоящее время пользователи бота успешно генерируют 15-25% от своего капитала ежедневно!

Бот все еще проходит проверки и исправления! Точность бота составляет 92%!
Чтобы достичь максимальной прибыли, следуйте этой инструкции:

🟢 1. Зарегистрируйтесь в букмекерской конторе 1WIN
[Если не открывается, воспользуйтесь VPN (Швеция). В Play Market/App Store есть много бесплатных сервисов, например: Vpnify, Planet VPN, Hotspot VPN и т.д.!]
      ❗️Без регистрации и промокода доступ к сигналам не будет открыт❗️

🟢 2. Пополните баланс своего счета.
🟢 3. Перейдите в раздел игр 1win и выберите игру.
🟢 4. Установите количество ловушек на три. Это важно!
🟢 5. Запросите сигнал у бота и ставьте ставки в соответствии с сигналами от бота.
🟢 6. В случае неудачного сигнала рекомендуем удвоить (x²) вашу ставку, чтобы полностью покрыть убыток с помощью следующего сигнала.""",

        choose='🌐 Выберите язык / Choose language',
        start='Сначала отправьте /start.',
        private='Доступно только в личном чате.'
    ),

    'en': dict(
        menu='Main menu:',
        registration='📱 Registration',
        instruction='📚 Instructions',
        language='🌐 Choose language',
        open='⚜️ OPEN MINI APP ⚜️',
        back='🔙 Back to main menu',

        pending="""⚠️ Error: Registration has not been confirmed!

✦ Complete registration using your personal link.

• You will automatically receive a notification when your registration is confirmed.""",

        registered="""✅ Registration successfully confirmed!

You can now open the Mini App.""",

        blocked='⛔ Access revoked. Contact support.',

        register='📱 🔶 Register',
        check='🔄 Check status',
        promo='Promo code:',

        guide="""🤖 The bot provides gaming signals.
⚜️ Instructions for using the bot.

Follow these steps to get started:

🟢 1. Register with 1WIN using your personal link, if permitted in your country.

❗️ Access will not be available until your registration is confirmed ❗️

🟢 2. Wait for automatic registration confirmation.

🟢 3. Return to the main menu.

🟢 4. Open the Mini App.

🟢 5. Explore the application interface.

⚠️ Gambling carries a risk of losing money. Signals do not guarantee winnings.

🔞 Adults only.""",

        choose='🌐 Выберите язык / Choose language',
        start='Send /start first.',
        private='Available in private chat only.'
    ),
}


def cb(text: str, action: str) -> dict:
    return {
        'text': text,
        'callback_data': action
    }


def open_app(text: str, settings: Settings) -> dict:
    return {
        'text': text,
        'web_app': {
            'url': settings.mini_app_url
        }
    }


def screen(
    user: User,
    settings: Settings,
    page: str = 'menu'
) -> Screen:

    lang = user.language
    t = COPY[lang]

    back = [
        cb(t['back'], 'menu')
    ]

    # Главное меню
    if page == 'menu':

        action = (
            open_app(t['open'], settings)
            if user.allowed
            else cb(t['open'], 'registration')
        )

        return Screen(
            t['menu'],
            [
                [
                    cb(t['registration'], 'registration'),
                    cb(t['instruction'], 'instruction')
                ],
                [
                    cb(t['language'], 'language')
                ],
                [
                    action
                ]
            ],
            banner_for('menu', lang)
        )

    # Инструкция
    if page == 'instruction':
        return Screen(
            t['guide'],
            [back]
        )

    # Выбор языка
    if page == 'language':
        return Screen(
            t['choose'],
            [
                [
                    cb('🇷🇺 Русский', 'lang:ru'),
                    cb('🇬🇧 English', 'lang:en')
                ],
                back
            ]
        )

    # Проверка страницы
    if page != 'registration':
        raise ValueError('Unknown screen')

    rows = []

    # Регистрация подтверждена
    if user.allowed:

        text = t['registered']

        rows.append([
            open_app(t['open'], settings)
        ])

    # Пользователь заблокирован
    elif user.status == 'blocked':

        text = t['blocked']

    # Регистрация не подтверждена
    else:

        text = t['pending']

        if settings.partner_promo_code:
            text += (
                f"\n\n{t['promo']} "
                f"{settings.partner_promo_code}"
            )

        rows.append([
            {
                'text': t['register'],
                'url': partner_link(
                    settings.partner_base_url,
                    user.sub1
                )
            }
        ])

    # Кнопки проверки и возврата
    rows.extend([
        [
            cb(t['check'], 'check_status')
        ],
        back
    ])

    return Screen(
        text,
        rows,
        banner_for('registration', lang)
    )
