import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.guild_member import db
from src.routes.user import user_bp
from src.routes.auth import auth_bp
from src.routes.bank import bank_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'hades_guild_b_secret_key_2024'

# Enable CORS for all routes
CORS(app, supports_credentials=True)

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(bank_bp, url_prefix='/api/bank')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Import all models to ensure they are registered
from src.models.guild_member import GuildMember
from src.models.achievement import Achievement, MemberAchievement
from src.models.bank_transaction import BankTransaction, BankAccount
from src.models.puzzle import Puzzle, PuzzleStage, PuzzleSolution

with app.app_context():
    db.create_all()
    
    # Create default owner if not exists
    owner = GuildMember.query.filter_by(email='erenabodie2009@gmail.com').first()
    if not owner:
        owner = GuildMember(
            email='erenabodie2009@gmail.com',
            nickname='سبيدي',
            title='سبيدي',
            position='المؤسس',
            role='owner'
        )
        owner.set_password('abodiemaka2009255')
        db.session.add(owner)
        db.session.commit()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
