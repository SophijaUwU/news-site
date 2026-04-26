from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

app = Flask(__name__)

# Настройка базы данных
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URL', 'sqlite:///db.sqlite3')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback-key-for-dev')

db = SQLAlchemy(app)


# Модель новости
class News(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<News {self.title}>'


# Создаём таблицы (один раз)
with app.app_context():
    db.create_all()


# Главная страница
@app.route('/')
def index():
    category = request.args.get('category', 'Все новости')
    if category == 'Все новости' or not category:
        news_list = News.query.order_by(News.created_at.desc()).all()
    else:
        news_list = News.query.filter_by(category=category).order_by(News.created_at.desc()).all()

    categories = ['Все новости', 'Спорт', 'Технологии', 'Культура', 'Наука', 'Юмор']
    return render_template('index.html', news=news_list, categories=categories, current_category=category)


# Страница добавления новости
@app.route('/add', methods=['GET', 'POST'])
def add_news():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        category = request.form['category']

        news = News(title=title, content=content, category=category)
        db.session.add(news)
        db.session.commit()

        return redirect(url_for('index'))

    categories = ['Спорт', 'Технологии', 'Культура', 'Наука', 'Юмор']
    return render_template('add_news.html', categories=categories)


# Детальная страница новости
@app.route('/news/<int:id>')
def news_detail(id):
    news_item = News.query.get_or_404(id)
    return render_template('news_detail.html', news=news_item)


if __name__ == '__main__':
    app.run(debug=True)