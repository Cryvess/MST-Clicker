"""English source text -> (Turkish, Russian)."""
CODES = ("en", "tr", "ru")
NAMES = ("English", "Türkçe", "Русский")
WORDS = {
 "CLICKER": ("CLICKER", "КЛИКЕР"),
 "Clicker": ("Tıklayıcı", "Кликер"),
 "Statistics": ("İstatistikler", "Статистика"),
 "Settings": ("Ayarlar", "Настройки"),
 "Developed by MST Team": ("MST Team yapımı", "Разработано MST Team"),
 "Clicks": ("Tıklamalar", "Клики"),
 "Mouse button": ("Fare tuşu", "Кнопка мыши"),
 "Left": ("Sol", "Левая"), "Right": ("Sağ", "Правая"), "Middle": ("Orta", "Средняя"),
 "Click interval": ("Tıklama aralığı", "Интервал"),
 "Click count": ("Tıklama sayısı", "Количество кликов"),
 "Unlimited": ("Sınırsız", "Без лимита"), "Fixed": ("Sabit", "Задано"),
 "Position": ("Konum", "Позиция"),
 "At cursor": ("İmleçte", "У курсора"), "Fixed point": ("Sabit nokta", "Точка"),
 "This session": ("Bu oturum", "Текущий сеанс"),
 "Total clicks": ("Toplam tıklama", "Всего кликов"),
 "Runs started": ("Başlatma sayısı", "Запусков"),
 "Active time": ("Aktif süre", "Время работы"),
 "Average clicks per second": ("Saniyedeki ortalama tıklama", "Среднее число кликов в секунду"),
 "Last run": ("Son çalışma", "Последний запуск"),
 "Global shortcuts": ("Genel kısayollar", "Горячие клавиши"),
 "Start or stop": ("Başlat veya durdur", "Старт или стоп"),
 "Capture position": ("Konum al", "Захват позиции"),
 "Application": ("Uygulama", "Приложение"),
 "Language": ("Dil", "Язык"),
 "Delay after pressing Start": ("Başlat sonrası bekleme", "Задержка после старта"),
 "Keep window on top": ("Pencereyi üstte tut", "Поверх всех окон"),
 "Ambient light follows the mouse": ("Ortam ışığı fareyi takip etsin", "Подсветка следует за мышью"),
 "Restart as administrator": ("Yönetici olarak yeniden başlat", "Перезапустить от администратора"),
 "Start clicking": ("Tıklamayı başlat", "Начать"),
 "Stop clicking": ("Tıklamayı durdur", "Остановить"),
 "Ready": ("Hazır", "Готов"),
 "Stopped": ("Durduruldu", "Остановлено"),
 "Shortcuts are active.": ("Kısayollar etkin.", "Горячие клавиши активны."),
 "A shortcut is taken. Choose two different, unused keys.": ("Bir kısayol kullanımda. İki farklı, boş tuş seçin.", "Клавиша занята. Выберите две разные свободные клавиши."),
 "Shortcut unavailable": ("Kısayol kullanılamıyor", "Клавиша недоступна"),
 "Capture in 3 s (or press {key})": ("3 sn sonra al ({key})", "Через 3 с ({key})"),
 "Move the mouse to the target. Capturing in 3 seconds.": ("Fareyi hedefe götürün. 3 saniye içinde alınacak.", "Наведите мышь на цель. Захват через 3 секунды."),
 "Position set to {x}, {y}": ("Konum ayarlandı: {x}, {y}", "Позиция: {x}, {y}"),
 "Starting in {n} s. Move the mouse to the target.": ("{n} sn içinde başlıyor. Fareyi hedefe götürün.", "Старт через {n} с. Наведите мышь на цель."),
 "Move the mouse off this window to begin.": ("Başlamak için fareyi bu pencerenin dışına çekin.", "Уберите мышь с этого окна."),
 "Clicking. Press {key} to stop.": ("Tıklanıyor. Durdurmak için {key}.", "Идут клики. Стоп: {key}."),
 "Windows blocked the click. Try running as administrator.": ("Windows tıklamayı engelledi. Yönetici olarak çalıştırmayı deneyin.", "Windows заблокировал клик. Запустите от администратора."),
 " ms": (" ms", " мс"), " s": (" sn", " с"), " clicks": (" tık", " кл."),
 "{m} min {s} s": ("{m} dk {s} sn", "{m} мин {s} с"),
}

def translate(lang, text, **args):
    if lang != "en" and text in WORDS:
        text = WORDS[text][CODES.index(lang) - 1]
    return text.format(**args) if args else text

WORDS.update({
 "Profile": ("Profil", "Профиль"), "Save": ("Kaydet", "Сохранить"), "Delete": ("Sil", "Удалить"),
 "Profile name": ("Profil adı", "Имя профиля"),
 "Marked points": ("İşaretli noktalar", "Точки"),
 "Mark on screen": ("Ekranda işaretle", "Отметить на экране"),
 "Clear points": ("Noktaları temizle", "Очистить точки"),
 "{n} points. {key} adds one at the cursor.": ("{n} nokta. {key} imleçteki yeri ekler.", "Точек: {n}. {key} добавляет под курсором."),
 "Left click to add points. Right click or Esc to finish.": ("Nokta eklemek için sol tıklayın. Bitirmek için sağ tık veya Esc.", "ЛКМ добавляет точки. ПКМ или Esc: готово."),
 "Mark at least one point first.": ("Önce en az bir nokta işaretleyin.", "Сначала отметьте хотя бы одну точку."),
 "Shortcut mode": ("Kısayol modu", "Режим клавиши"),
 "Press to toggle": ("Bas: aç / kapat", "Нажать: вкл/выкл"),
 "Hold to click": ("Basılı tutunca tıkla", "Кликать, пока зажата"),
 "Hold {key} to click": ("Tıklamak için {key} basılı tutun", "Зажмите {key} для кликов"),
 "Check for updates": ("Güncellemeleri kontrol et", "Проверить обновления"),
 "Download update": ("Güncellemeyi indir", "Скачать обновление"),
 "Checking...": ("Kontrol ediliyor...", "Проверка..."),
 "You have the latest version.": ("En güncel sürümü kullanıyorsunuz.", "У вас последняя версия."),
 "Could not check for updates.": ("Güncelleme kontrol edilemedi.", "Не удалось проверить обновления."),
 "Version {v} is available.": ("{v} sürümü yayınlandı.", "Доступна версия {v}."),
 "Updates are not set up in this build.": ("Bu sürümde güncelleme adresi ayarlı değil.", "Обновления не настроены в этой сборке."),
})

WORDS.update({
 "Press a key or mouse button (Esc cancels)": ("Bir tuşa veya mouse tuşuna basın (Esc: iptal)", "Нажмите клавишу или кнопку мыши (Esc: отмена)"),
 "The two shortcuts must be different.": ("İki kısayol farklı olmalı.", "Горячие клавиши должны различаться."),
 "Middle click cannot be both the shortcut and the clicked button.": ("Orta tuş hem kısayol hem tıklanan tuş olamaz.", "Средняя кнопка не может быть и клавишей, и кликом."),
})
