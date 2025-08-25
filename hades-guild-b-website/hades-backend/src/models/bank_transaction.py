from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class BankTransaction(db.Model):
    __tablename__ = 'bank_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    from_member_id = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=True)
    to_member_id = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    transaction_type = db.Column(db.String(50), nullable=False)  # transfer, deposit, withdrawal, reward
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='completed')  # pending, completed, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_by = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'from_member_id': self.from_member_id,
            'to_member_id': self.to_member_id,
            'amount': self.amount,
            'transaction_type': self.transaction_type,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'processed_by': self.processed_by
        }

class BankAccount(db.Model):
    __tablename__ = 'bank_accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=False, unique=True)
    balance = db.Column(db.Float, default=0.0)
    account_number = db.Column(db.String(20), unique=True, nullable=False)
    is_frozen = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'member_id': self.member_id,
            'balance': self.balance,
            'account_number': self.account_number,
            'is_frozen': self.is_frozen,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

