import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from data_models import db, Author, Book

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
)

db.init_app(app)

@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    message = None
    if request.method == 'POST':
        name = request.form['name']
        birth_date = datetime.strptime(request.form['birthdate'], '%Y-%m-%d').date()
        death_str = request.form.get('date_of_death')
        date_of_death = (
            datetime.strptime(death_str, '%Y-%m-%d').date() if death_str else None
        )

        author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(author)
        db.session.commit()
        message = f"Author '{name}' was added successfully!"

    return render_template('add_author.html', message=message)

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    message = None
    if request.method == 'POST':
        book = Book(
            title=request.form['title'],
            isbn=request.form['isbn'],
            publication_year=int(request.form['publication_year']),
            author_id=int(request.form['author_id'])
        )
        db.session.add(book)
        db.session.commit()
        message = f"Book '{book.title}' was added successfully!"

    authors = Author.query.order_by(Author.name).all()
    return render_template('add_book.html', authors=authors, message=message)

@app.route('/')
def home():
    sort = request.args.get('sort', 'title')
    search = request.args.get('q', '').strip()

    query = Book.query.join(Author)
    if search:
        query = query.filter(Book.title.ilike(f"%{search}%"))

    if sort == 'author':
        query = query.order_by(Author.name, Book.title)
    elif sort == 'year':
        query = query.order_by(Book.publication_year)
    else:
        query = query.order_by(Book.title)

    books = query.all()
    no_results = bool(search) and not books
    return render_template('home.html', books=books, sort=sort, search=search, no_results=no_results)

@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        flash("Book not found.")
        return redirect(url_for('home'))

    author = book.author
    title = book.title
    db.session.delete(book)
    db.session.commit()

    if not author.books:
        db.session.delete(author)
        db.session.commit()

    flash(f"Book '{title}' was deleted successfully.")
    return redirect(url_for('home'))

@app.route('/author/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    author = db.session.get(Author, author_id)
    if author is None:
        flash("Author not found.")
        return redirect(url_for('home'))
    name = author.name
    db.session.delete(author)
    db.session.commit()
    flash(f"Author '{name}' and all their books were deleted successfully.")
    return redirect(url_for('home'))

# with app.app_context():
#    db.create_all()