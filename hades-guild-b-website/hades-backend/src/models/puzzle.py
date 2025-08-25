from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Puzzle(db.Model):
    __tablename__ = 'puzzles'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    difficulty = db.Column(db.String(20), nullable=False)  # easy, medium, hard
    total_stages = db.Column(db.Integer, default=1)
    reward_points = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=False)
    
    # Relationship with puzzle stages
    stages = db.relationship('PuzzleStage', backref='puzzle', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'difficulty': self.difficulty,
            'total_stages': self.total_stages,
            'reward_points': self.reward_points,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_by': self.created_by
        }

class PuzzleStage(db.Model):
    __tablename__ = 'puzzle_stages'
    
    id = db.Column(db.Integer, primary_key=True)
    puzzle_id = db.Column(db.Integer, db.ForeignKey('puzzles.id'), nullable=False)
    stage_number = db.Column(db.Integer, nullable=False)
    encryption_type = db.Column(db.String(50), nullable=False)
    encrypted_content = db.Column(db.Text, nullable=False)
    solution = db.Column(db.String(500), nullable=False)
    is_final_stage = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'puzzle_id': self.puzzle_id,
            'stage_number': self.stage_number,
            'encryption_type': self.encryption_type,
            'encrypted_content': self.encrypted_content,
            'is_final_stage': self.is_final_stage
        }

class PuzzleSolution(db.Model):
    __tablename__ = 'puzzle_solutions'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('guild_members.id'), nullable=False)
    puzzle_id = db.Column(db.Integer, db.ForeignKey('puzzles.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('puzzle_stages.id'), nullable=False)
    submitted_answer = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'member_id': self.member_id,
            'puzzle_id': self.puzzle_id,
            'stage_id': self.stage_id,
            'submitted_answer': self.submitted_answer,
            'is_correct': self.is_correct,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None
        }

