
from flask import Flask, render_template
from config import Config
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.voting import voting_bp
app = Flask(__name__)
app.config.from_object(Config)

# Register Authentication Routes
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(voting_bp)


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
