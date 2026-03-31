# Импорт библиотек для выполнения специфических специализированных задач, а именно:
# Flask -- управление запросами, отрисовкой шаблонов и адресами с переадресацией.
from flask import Flask, request, render_template, redirect, url_for, flash
# Flask_login -- проектирование и осуществление системы регистрации и логирования.
from flask_login import LoginManager, UserMixin, login_user, current_user, login_required, logout_user
# Flask_sqlalchemy -- формирование базы данных.
from flask_sqlalchemy import SQLAlchemy
# Urllib.parse -- шифрование адресных данных.
from urllib.parse import quote
# Werkzeug.security -- хеширование паролей.
from werkzeug.security import generate_password_hash, check_password_hash
# Datetime -- данные о текущем времени.
import datetime
# Jinja2 -- шаблонизатор, встроенный в Flask, в отдельном импорте не нуждается.


# Создание приложения и определение адреса папки для хранения CSS-файлов
app = Flask(__name__)
app.static_folder = './static/'

# Задавание базовых переменных и зависимостей согласно документации
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///forum_database.db'
app.config['SECRET_KEY'] = 'uc3w46u486br89eg7bstb8'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'unknown_user'
theme_number = 1


# Создание классов для сохранения добавляемого на сайт контента в базу данных (БД).
# Класс-БД-модель ПОЛЬЗОВАТЕЛЬ.
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(35), unique=True)
    password = db.Column(db.String(100), nullable=False, unique=True)

    # Метод-связка элемента "Пользователь" с соответствующим элементом класса "Сообщение".
    messages = db.relationship('Message', back_populates='author', cascade='all, delete-orphan')


# Класс-БД-модель ТЕМА (обсуждения).
class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    theme = db.Column(db.String(500), unique=True)

    # Метод-связка элемента "Тема" с соответствующим элементом класса "Сообщение"
    messages = db.relationship('Message', back_populates='topic', cascade='all, delete-orphan')


# Класс-БД-модель СООБЩЕНИЕ.
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message_text = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.datetime.now())
    reply_to = db.Column(db.String(20), default='')

    # Методы-связки элементов "Сообщение" с соответствующими элементом классов "Пользователь" и "Тема"
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    topic_id = db.Column(db.Integer, db.ForeignKey('topic.id'))
    author = db.relationship('User', back_populates='messages')
    topic = db.relationship('Topic', back_populates='messages')


# Обязательная конструкция для отслеживания ID текущего пользователя.
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Инициализация срабатывания спецфункции в случае взаимодействия с незарегистрированным пользователем.
@login_manager.unauthorized_handler
def unauthorized():
    # Перенаправление во избежание взаимодействия с контентом, доступным только для авторизованных пользователей.
    return redirect(url_for(login_manager.login_view))


# Адрес страницы регистрации и последующие функции.
@app.route('/registrate', methods=['GET', 'POST'])
def registrate():
    if request.method == 'POST':
        # Получение никнейма, пароля и его дубликата из форм по POST-запросу.
        username = request.form['username']
        password = request.form['password']
        password2 = request.form['password2']

        if password == password2:
            # Хеширование созданного пароля в случае его правильного ввода в целях безопасности.
            hashed_password = generate_password_hash(password)
            # Создание БД-модели на основе полученных данных.
            user = User(username=username, password=hashed_password)

            try:
                # Попытка добавить объект в БД и ее дальнейшее обновление.
                db.session.add(user)
                db.session.commit()
                # Сопровождение процесса сообщениями для его отслеживания.
                print(f'Создан пользователь {user.username} с ID: {user.id}')
                flash('Регистрация прошла успешно!!!', category='success')
                return redirect(url_for('login'))

            except:
                # Сообщение для уведомления о невозможности регистрации.
                print(f'Пользователь с таким именем уже существует!!!')
                flash('Пользователь с таким именем уже существует!', category='error')

        else:
            print('Не одинаково введен пароль в поля!!!')
            flash('Не одинаково введен пароль в поля!!!', category='error')

    return render_template('registration/parts/for_body/regist_form.html')


# Адрес для авторизации зарегистрированного пользователя.
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Получение никнейма и пароля из форм по POST-запросу.
        username = request.form['username']
        password = request.form['password']
        # "Выцепление" информации о пользователе с введенными параметрами.
        user = User.query.filter_by(username=username).first()
        print(user)

        if user and check_password_hash(user.password, password):
            # Перенаправление на главную страницу в случае существования пользователя и корректности пароля.
            login_user(user)
            flash('Вход прошел успешно!!!', category='success')
            print(f'Пользователь {user.username} вошел в систему!!!')
            return redirect(url_for('main'))
        else:
            flash('Неверная пара Логин/Пароль!!!', category='error')

    return render_template('registration/parts/for_body/login_form.html')


# Адрес направляющий пользователя на лицевую страницу в случае выхода из системы.
@app.route('/logout', methods=['GET'])
def logout():
    flash('Вы вышли из системы!!!', category='success')
    logout_user()
    return redirect('/')


# Адрес спецфункции для уведомления о необходимости регистрации.
@app.route('/unknown_user', methods=['GET'])
def unknown_user():
    return render_template('unknown_user.html')


# Адрес лицевой страницы.
@app.route('/', methods=['GET', 'POST'])
def welcome():
    return render_template('registration/parts/for_body/w_main.html')


# Адрес главной страницы.
@app.route('/main', methods=['GET', 'POST'])
def main():
    # "Выцепление" данных о всех существующих темах в БД для дальнейшего отображения на странице.
    topics = Topic.query.all()

    return render_template('main/main.html', theme_number=theme_number, topics=topics)


# Промежуточный адрес для добавления новых тем.
@app.route('/topic_add', methods=['GET', 'POST'])
# Декоратор, позволяющий функции сработать только если пользователь авторизован.
@login_required
def add_topic():
    # Получение темы для обсуждения из формы по POST-запросу.
    theme = request.form['topic_theme']
    created_topics = Topic.query.all()

    # Проверка на наличие дубликата введенной темы, а также спецсимвола "/".
    for topic in created_topics:
        if topic.theme == theme:
            print(f'Тема {theme} уже существует!!!')
            flash('Такая тема уже существует!!!', category='error')
            return redirect(url_for('main'))
        elif '/' in theme:
            print('Пожалуйста, воздержитесь от использования знака \"/\"')
            flash('Пожалуйста, воздержитесь от использования знака \"/\"', category='error')
            return redirect(url_for('main'))

    # Создание объекта ТЕМА и добавление в БД по прохождении прошлых проверок.
    topic = Topic(theme=theme)
    db.session.add(topic)
    db.session.commit()
    print(f'Создана тема " {topic.theme} " с ID:{topic.id}')
    flash('Тема создана успешно!!!', category='success')
    return redirect(url_for('main'))


# Адрес страницы, где отображаются сообщения под конкретной темой.
@app.route('/forum/<theme>/<theme_id>', methods=['GET', 'POST'])
def ver_a(theme, theme_id):
    # "Выцепление" всех сообщений, написанных под данной темой.
    messages = Message.query.filter_by(topic_id=theme_id).all()

    return render_template('forum/test.html', theme=theme, theme_id=theme_id, messages=messages)


# Промежуточный адрес для добавления новых сообщений.
@app.route('/forum/<theme>/<theme_id>/add_post', methods=['GET', 'POST'])
@login_required
def add_post(theme, theme_id):
    # Шифрование спецсимволов во избежание некорректной обработки адреса.
    theme = quote(theme, safe='')

    author_id = current_user.id
    topic_id = theme_id
    message_text = request.form['comment']
    reply_to = request.form['reply_to']

    # Создание модели СООБЩЕНИЕ для добавления в БД.
    message = Message(
        message_text=message_text,
        author_id=author_id,
        topic_id=topic_id,
        reply_to=reply_to,
        created_at=datetime.datetime.now()
    )
    db.session.add(message)
    db.session.commit()

    return redirect(f'/forum/{theme}/{theme_id}')


# Адрес страницы просмотра сообщений конкретного пользователя под темой.
@app.route('/<theme>/coms_of_user/<author_id>', methods=['GET', 'POST'])
@login_required
def user_check(theme, author_id):
    # "Выцепление" данных о сообщениях пользователя и темы под которой они написаны.
    topic_of_messages = Topic.query.filter_by(theme=theme).one()
    messages_of_user = Message.query.filter_by(author_id=author_id, topic_id=topic_of_messages.id)

    return render_template(
        'coments/user-coments.html',
        theme=theme,
        theme_id=topic_of_messages.id,
        messages_of_user=messages_of_user
    )


# Конструкция обеспечивающая запуск приложения только из текущего главного файла.
if '__main__' == __name__:
    with app.app_context():
        db.create_all()
    app.run(debug=True)
