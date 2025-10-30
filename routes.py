from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user, login_user, logout_user, login_required
from app import db
from models import User, Petition, Signature
from forms import LoginForm, SignupForm, PetitionForm, AdminPetitionForm, SignatureForm

bp = Blueprint('main', __name__)


def is_admin():
    return current_user.is_authenticated and current_user.is_admin


@bp.route('/')
def index():
    petitions = Petition.query.order_by(Petition.created_at.desc()).all()
    return render_template('index.html', petitions=petitions, title="Petitions")


@bp.route('/petition/<int:pid>')
def petition_detail(pid):
    petition = Petition.query.get_or_404(pid)
    already_signed = False
    if current_user.is_authenticated:
        already_signed = Signature.query.filter_by(petition_id=pid, user_id=current_user.id).first() is not None
    form = SignatureForm()
    return render_template('detail.html',
                           petition=petition,
                           already_signed=already_signed,
                           form=form,
                           title=petition.title)


@bp.route('/petition/create', methods=['GET', 'POST'])
@login_required
def petition_create():
    # user creates open petition
    form = PetitionForm()
    if form.validate_on_submit():
        p = Petition(
            title=form.title.data.strip(),
            text=form.text.data.strip(),
            status="open",
            user_id=current_user.id
        )
        db.session.add(p)
        db.session.commit()
        flash("Petition created", "success")
        return redirect(url_for('main.index'))
    return render_template('petition_form.html', form=form, title="Create petition")


@bp.route('/petition/<int:pid>/edit', methods=['GET', 'POST'])
@login_required
def petition_edit(pid):
    if not is_admin():
        flash("Only admin can edit petitions", "warning")
        return redirect(url_for('main.petition_detail', pid=pid))

    petition = Petition.query.get_or_404(pid)
    form = AdminPetitionForm(obj=petition)

    if form.validate_on_submit():
        petition.title = form.title.data.strip()
        petition.text = form.text.data.strip()
        petition.status = form.status.data

        # handle tags (admin version)
        raw_tags = form.tags.data or ""
        tag_names = [t.strip() for t in raw_tags.split(",") if t.strip()]
        new_tags = []
        from models import Tag  # local import to avoid circular import
        for name in tag_names:
            tag = Tag.query.filter_by(name=name).first()
            if not tag:
                tag = Tag(name=name)
                db.session.add(tag)
            new_tags.append(tag)
        petition.tags = new_tags

        db.session.commit()
        flash("Petition updated", "success")
        return redirect(url_for('main.petition_detail', pid=petition.id))

    else:
        form = AdminPetitionForm(obj=petition)
        form.tags.data = ", ".join([t.name for t in petition.tags])

    return render_template('petition_form.html', form=form, title="Edit petition")


@bp.route('/petition/<int:pid>/delete', methods=['POST'])
@login_required
def petition_delete(pid):
    if not is_admin():
        flash("Only admin can delete petitions", "warning")
        return redirect(url_for('main.petition_detail', pid=pid))
    petition = Petition.query.get_or_404(pid)
    db.session.delete(petition)
    db.session.commit()
    flash("Petition deleted", "success")
    return redirect(url_for('main.index'))


@bp.route('/petition/<int:pid>/sign', methods=['POST'])
@login_required
def petition_sign(pid):
    petition = Petition.query.get_or_404(pid)

    if petition.status != "open":
        flash("This petition is closed.", "warning")
        return redirect(url_for('main.petition_detail', pid=pid))

    exists = Signature.query.filter_by(petition_id=pid, user_id=current_user.id).first()
    if exists:
        flash("You have already signed this petition.", "info")
        return redirect(url_for('main.petition_detail', pid=pid))

    form = SignatureForm()
    if form.validate_on_submit():
        sig = Signature(
            petition_id=pid,
            user_id=current_user.id,
            full_name=current_user.username,
            email=current_user.email or f"{current_user.username}@example.local",
            comment=form.comment.data.strip() if form.comment.data else ""
        )
        db.session.add(sig)
        petition.signatures_count += 1
        db.session.commit()
        flash("Thank you for signing!", "success")
    return redirect(url_for('main.petition_detail', pid=pid))


@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = SignupForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Account created, you can log in now", "success")
        return redirect(url_for('main.login'))
    return render_template('registration/signup.html', form=form, title="Sign up")


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            return redirect(url_for('main.index'))
        flash("Invalid credentials", "danger")
    return render_template('registration/login.html', form=form, title="Login")


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))
