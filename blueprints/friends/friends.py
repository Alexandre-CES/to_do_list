from flask import Blueprint,request, redirect, url_for, session, render_template
from database.connection import db
from database.models import *
from helpers.auth import *

bp = Blueprint('friends', __name__, template_folder='../templates', url_prefix='/friends')
bp.before_request(require_login)

@bp.route('/friends', endpoint='friends')
def friends_f():

    id = session['user_id']

    friends = []
    
    user_friends = db.session.query(Friend).filter_by(user_id=id).all()

    for user_friend in user_friends:
        friend_info = db.session.query(User).filter_by(id=user_friend.friend_id).first()
        if friend_info:
            friends.append({'username':friend_info.username, 'user':friend_info.user, 'id':friend_info.id})

    return render_template('friends/friends.html', friends=friends)

#olhar tabela do amiguinho
@bp.route('/see_friend_tasks/<int:friend_id>', endpoint='see_friend_tasks')
def see_friend_task(friend_id):

    id = session['user_id']

    if not id:
        return redirect(url_for('/login'))

    is_friend = Friend.query.filter_by(user_id=id, friend_id=friend_id).first()
    if not is_friend:
        return 
    else:
        db.session.query(User).filter_by(id=id).all()
        friend_tasks = db.session.query(Task).filter_by(user_id=friend_id).all()

        friend_user = db.session.query(User).filter_by(id=friend_id).first()
        friend_username_info = friend_user.username

        if len(friend_username_info) > 10:
            friend_username = friend_username_info[:10]
        else:
            friend_username = friend_username_info        

        return render_template('friends/see_friend_tasks.html', friend_tasks=friend_tasks, friend_username=friend_username)

def redirect_add_friend(error=None):
    if error:
        return redirect(url_for('friends.add_friend', errors=[error]))

    return redirect(url_for('friends.add_friend'))

@bp.route('/add_friend', methods=['GET'])
def add_friend():
    user_id = session['user_id']

    requests = (
        db.session.query(User)
        .join(Request, Request.user_id == User.id)
        .filter(Request.requested_id == user_id)
        .all()
    )

    errors = request.args.getlist('errors')

    return render_template(
        'friends/add_friend.html',
        user_id=user_id,
        requests=requests,
        errors=errors
    )

@bp.route('/add_friend', methods=['POST'])
def send_friend_request():
    user_id = int(session['user_id'])
    requested_id = request.form.get('requested_id', type=int)

    # Validations
    if requested_id is None:
        return redirect_add_friend('Insira um ID válido')

    if requested_id == user_id:
        return redirect_add_friend('Não há como enviar para si mesmo')

    if not db.session.get(User, requested_id):
        return redirect_add_friend('Usuário não existe')

    # Check friendship
    already_friends = db.session.query(Friend).filter_by(
        user_id=user_id,
        friend_id=requested_id
    ).first()

    if already_friends:
        return redirect_add_friend('Vocês já são amigos')

    # Check sent request
    sent_request = db.session.query(Request).filter_by(
        user_id=user_id,
        requested_id=requested_id
    ).first()

    if sent_request:
        return redirect_add_friend('Solicitação já enviada')

    # Check received request
    received_request = db.session.query(Request).filter_by(
        user_id=requested_id,
        requested_id=user_id
    ).first()

    # Accept request
    if received_request:
        db.session.delete(received_request)

        db.session.add_all([
            Friend(user_id=user_id, friend_id=requested_id),
            Friend(user_id=requested_id, friend_id=user_id)
        ])

    # Send request
    else:
        db.session.add(
            Request(user_id=user_id, requested_id=requested_id)
        )

    db.session.commit()

    return redirect_add_friend()

#accept request
@bp.route('/accept_friend_request/<int:request_id>', endpoint='accept_friend_request')
def accept_friend_request(request_id):

    id = session['user_id']

    request = db.session.query(Request).filter_by(user_id=request_id, requested_id=id).first()
    db.session.delete(request)
    db.session.commit()

    new_friend = Friend(user_id=id, friend_id=request_id)
    db.session.add(new_friend)
    db.session.commit()
    new_friend = Friend(user_id=request_id, friend_id=id)
    db.session.add(new_friend)
    db.session.commit()

    return redirect(url_for('friends.add_friend'))

#reject request
@bp.route('/reject_friend_request/<int:request_id>', endpoint='reject_friend_request')
def reject_friend_request(request_id):

    id = session['user_id']
    
    request = db.session.query(Request).filter_by(user_id=request_id, requested_id=id).first()
    db.session.delete(request)
    db.session.commit()
    return redirect(url_for('friends.add_friend'))