from flask import Blueprint, request, jsonify, session
from src.models.guild_member import GuildMember, db
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'البريد الإلكتروني وكلمة المرور مطلوبان'}), 400
        
        # Check for owner credentials first
        if email == 'erenabodie2009@gmail.com' and password == 'abodiemaka2009255':
            # Create or get owner account
            owner = GuildMember.query.filter_by(email=email).first()
            if not owner:
                owner = GuildMember(
                    email=email,
                    nickname='سبيدي',
                    title='سبيدي',
                    position='المؤسس',
                    role='owner'
                )
                owner.set_password(password)
                db.session.add(owner)
                db.session.commit()
            
            owner.last_login = datetime.utcnow()
            db.session.commit()
            
            session['user_id'] = owner.id
            return jsonify({
                'success': True,
                'user': {
                    'email': owner.email,
                    'nickname': owner.nickname,
                    'role': owner.role
                }
            })
        
        # Check for regular members
        member = GuildMember.query.filter_by(email=email).first()
        if member and member.check_password(password) and member.is_active:
            member.last_login = datetime.utcnow()
            db.session.commit()
            
            session['user_id'] = member.id
            return jsonify({
                'success': True,
                'user': {
                    'email': member.email,
                    'nickname': member.nickname,
                    'role': member.role
                }
            })
        
        return jsonify({'success': False, 'message': 'بيانات تسجيل الدخول غير صحيحة'}), 401
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'حدث خطأ في الخادم'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'success': True, 'message': 'تم تسجيل الخروج بنجاح'})

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'غير مسجل الدخول'}), 401
    
    member = GuildMember.query.get(user_id)
    if not member or not member.is_active:
        session.pop('user_id', None)
        return jsonify({'success': False, 'message': 'المستخدم غير موجود'}), 401
    
    return jsonify({
        'success': True,
        'user': {
            'email': member.email,
            'nickname': member.nickname,
            'role': member.role
        }
    })

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        nickname = data.get('nickname', '').strip()
        
        if not email or not password or not nickname:
            return jsonify({'success': False, 'message': 'جميع الحقول مطلوبة'}), 400
        
        # Check if email already exists
        if GuildMember.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'البريد الإلكتروني مستخدم بالفعل'}), 400
        
        # Create new member
        new_member = GuildMember(
            email=email,
            nickname=nickname,
            title=nickname,
            role='user'
        )
        new_member.set_password(password)
        
        db.session.add(new_member)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم إنشاء الحساب بنجاح'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'حدث خطأ في الخادم'}), 500

