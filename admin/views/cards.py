from flask import render_template, request, url_for, redirect, session, flash, jsonify

from admin import app
from lib.db import db
from lib.models import Card, Category

import os
import uuid
from werkzeug.utils import secure_filename

# Flaskアプリ直下の static/uploads に保存するためのパス
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'uploads')
UPLOAD_FOLDER = os.path.abspath(UPLOAD_FOLDER)  # 絶対パスに変換
# フォルダが存在しなければ作成
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    cards = Card.query.order_by(Card.id.desc()).all()
    return render_template('cards/index.html', cards=cards)

@app.route('/new')
def new():
    categories = Category.query.order_by(Category.id).all()
    return render_template('cards/new.html', categories=categories)

@app.route('/create', methods=['POST'])
def create():
    name = request.form.get('name')
    category_id = request.form.get('category_id', type=int)
    civilization = request.form.get('civilization')
    power = request.form.get('power')
    cost = request.form.get('cost')
    race_name = request.form.get('race_name')
    card_effect = request.form.get('card_effect')
        # ファイルアップロード処理
    file = request.files.get('image')  # フォームの input name="image"
    filename = None
    if file and file.filename != "":
        ext = os.path.splitext(file.filename)[1]  # 拡張子を取得（例: '.jpg'）
        filename = f"{uuid.uuid4().hex}{ext}"    # UUID + 拡張子
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        print(f"保存先: {save_path}")
        file.save(save_path)

    card = Card(name=name, category_id=category_id, civilization=civilization, power=power, cost=cost, race_name=race_name, card_effect=card_effect, image=filename)

    try:
        db.session.add(card)
        db.session.commit()
    except Exception as e:
        print(e)
        flash('登録できませんでした')
        return redirect(url_for('new'))
    flash('登録しました')
    return redirect(url_for('index'))

@app.route('/cards/<int:id>')
def show(id):
    card = Card.query.get(id)
    return render_template('cards/show.html', card=card)

@app.route('/cards/<int:id>/edit')
def edit(id):
    card = Card.query.get(id)
    categories = Category.query.order_by(Category.id).all()
    return render_template('cards/edit.html', card=card, categories=categories)

@app.route('/cards/<int:id>/update', methods=['POST'])
def update(id):
    name = request.form.get('name')
    category_id = request.form.get('category_id', type=int)
    civilization = request.form.get('civilization')
    power = request.form.get('power')
    cost = request.form.get('cost')
    race_name = request.form.get('race_name')
    card_effect = request.form.get('card_effect')
        # ファイルアップロード処理
    file = request.files.get('image')  # フォームの input name="image"
    filename = None
    if file and file.filename != "":
        ext = os.path.splitext(file.filename)[1]  # 拡張子を取得（例: '.jpg'）
        filename = f"{uuid.uuid4().hex}{ext}"    # UUID + 拡張子
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        print(f"保存先: {save_path}")
        file.save(save_path)
    
    card = Card.query.get(id)
    if not card:
        flash("カードが見つかりませんでした")
        return redirect(url_for('index'))

    card.name = name
    card.category_id = category_id 
    card.civilization = civilization 
    card.power = power 
    card.cost = cost 
    card.race_name = race_name 
    card.card_effect = card_effect 
    # 画像ファイルがあったときだけ上書き
    if filename:
        card.image = filename

    try:
        db.session.merge(card)
        db.session.commit()
    except Exception as e:
        print(e)
        flash('更新できませんでした')
        return redirect(url_for('new'))
    flash('更新しました')
    return redirect(url_for('show', id=card.id))

@app.route('/cards/<int:id>/delete', methods=['POST'])
def delete(id):
    card = Card.query.get(id)
    db.session.delete(card)
    db.session.commit()
    flash('削除しました')
    return redirect(url_for('index'))

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('image')
    if not file or file.filename == '':
        return jsonify(success=False, message="ファイルがありません")

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    print(f"保存先: {save_path}")
    try:
        file.save(save_path)

        # 保存したファイル名からDBのCardを検索（imageカラムがfilenameと一致するもの）
        card = Card.query.filter_by(image=filename).first()
        if card:
            cost = card.cost if card.cost is not None else 0
            name = card.name if card.name else "不明"
        else:
            cost = 0
            name = "不明"

        return jsonify(success=True, filename=filename, cost=cost, name=name)
    except Exception as e:
        print("ファイル保存エラー:", e)
        return jsonify(success=False, message="ファイル保存に失敗しました")
