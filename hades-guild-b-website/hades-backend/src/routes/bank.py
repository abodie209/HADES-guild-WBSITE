from flask import Blueprint, request, jsonify, session
from src.models.guild_member import GuildMember, db
from src.models.bank_transaction import BankTransaction, BankAccount
from datetime import datetime
import random
import string

bank_bp = Blueprint('bank', __name__)

def generate_account_number():
    return ''.join(random.choices(string.digits, k=10))

@bank_bp.route('/account', methods=['GET'])
def get_account():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'غير مسجل الدخول'}), 401
    
    member = GuildMember.query.get(user_id)
    if not member:
        return jsonify({'success': False, 'message': 'المستخدم غير موجود'}), 401
    
    # Get or create bank account
    account = BankAccount.query.filter_by(member_id=user_id).first()
    if not account:
        account = BankAccount(
            member_id=user_id,
            account_number=generate_account_number(),
            balance=0.0
        )
        db.session.add(account)
        db.session.commit()
    
    return jsonify({
        'success': True,
        'account': account.to_dict(),
        'member': {
            'nickname': member.nickname,
            'title': member.title,
            'position': member.position
        }
    })

@bank_bp.route('/transactions', methods=['GET'])
def get_transactions():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'غير مسجل الدخول'}), 401
    
    # Get transactions for this user
    transactions = BankTransaction.query.filter(
        (BankTransaction.from_member_id == user_id) | 
        (BankTransaction.to_member_id == user_id)
    ).order_by(BankTransaction.created_at.desc()).limit(50).all()
    
    return jsonify({
        'success': True,
        'transactions': [t.to_dict() for t in transactions]
    })

@bank_bp.route('/transfer', methods=['POST'])
def transfer_money():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'غير مسجل الدخول'}), 401
    
    try:
        data = request.get_json()
        to_email = data.get('to_email', '').strip()
        amount = float(data.get('amount', 0))
        description = data.get('description', '').strip()
        
        if not to_email or amount <= 0:
            return jsonify({'success': False, 'message': 'بيانات غير صحيحة'}), 400
        
        # Get sender account
        sender_account = BankAccount.query.filter_by(member_id=user_id).first()
        if not sender_account or sender_account.balance < amount:
            return jsonify({'success': False, 'message': 'رصيد غير كافي'}), 400
        
        # Get receiver
        receiver = GuildMember.query.filter_by(email=to_email).first()
        if not receiver:
            return jsonify({'success': False, 'message': 'المستقبل غير موجود'}), 404
        
        # Get or create receiver account
        receiver_account = BankAccount.query.filter_by(member_id=receiver.id).first()
        if not receiver_account:
            receiver_account = BankAccount(
                member_id=receiver.id,
                account_number=generate_account_number(),
                balance=0.0
            )
            db.session.add(receiver_account)
        
        # Perform transfer
        sender_account.balance -= amount
        receiver_account.balance += amount
        
        # Record transaction
        transaction = BankTransaction(
            from_member_id=user_id,
            to_member_id=receiver.id,
            amount=amount,
            transaction_type='transfer',
            description=description,
            status='completed'
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم التحويل بنجاح'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ في التحويل'}), 500

@bank_bp.route('/members', methods=['GET'])
def get_bank_members():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'غير مسجل الدخول'}), 401
    
    # Check if user has permission to view members
    current_user = GuildMember.query.get(user_id)
    if not current_user or current_user.role not in ['owner', 'admin', 'minister']:
        return jsonify({'success': False, 'message': 'ليس لديك صلاحية لعرض الأعضاء'}), 403
    
    members = GuildMember.query.filter_by(is_active=True).all()
    members_data = []
    
    for member in members:
        account = BankAccount.query.filter_by(member_id=member.id).first()
        member_data = member.to_dict()
        member_data['balance'] = account.balance if account else 0.0
        members_data.append(member_data)
    
    return jsonify({
        'success': True,
        'members': members_data
    })

