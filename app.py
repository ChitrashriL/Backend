from flask import Flask
from flask_cors import CORS
from database import db
from models import Admin,Opportunity,PasswordResetToken
from routes.auth import auth_bp
from routes.opportunities import opp_bp

app=Flask(__name__)
app.config['SECRET_KEY']='qatar-foundation-secret-key'
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///qatar.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False

CORS(app,supports_credentials=True)
db.init_app(app)

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(opp_bp,url_prefix='/api/opportunities')

with app.app_context():
    db.create_all()
    print("Database created sucessfully")

if __name__ == '__main__':
    print("statring server...")
    app.run(debug=False)
    