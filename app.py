from flask import Flask, jsonify, make_response, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from models import db, User, Review, Game

class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_COMPACT = False

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate = Migrate(app, db)

    @app.route('/games')
    def games():

        games = []
        for game in Game.query.all():
            game_dict = {
                "title": game.title,
                "genre": game.genre,
                "platform": game.platform,
                "price": game.price,
            }
            games.append(game_dict)

        response = make_response(
            games,
            200
        )

        return response



    @app.route('/games/<int:id>')
    def game_by_id(id):
        game = Game.query.filter(Game.id == id).first()
        
        game_dict = game.to_dict()

        response = make_response(
            game_dict,
            200
        )

        return response


    @app.route('/reviews', methods=['GET', 'POST'])
    def reviews():

        if request.method == 'GET':
            reviews = []
            for review in Review.query.all():
                review_dict = review.to_dict()
                reviews.append(review_dict)

            response = make_response(
                reviews,
                200
            )

            return response

        elif request.method == 'POST':
            new_review = Review(
                score=request.form.get("score"),
                comment=request.form.get("comment"),
                game_id=request.form.get("game_id"),
                user_id=request.form.get("user_id"),
            )

            db.session.add(new_review)
            db.session.commit()

            review_dict = new_review.to_dict()

            response = make_response(
                review_dict,
                201
            )

            return response




    @app.route('/reviews/<int:id>', methods=['GET', 'PATCH', 'DELETE'])
    def review_by_id(id):
        review = Review.query.filter(Review.id == id).first()

        if review == None:
            response_body = {
                "message": "This record does not exist in our database. Please try again."
            }
            response = make_response(response_body, 404)

            return response

        else:
            if request.method == 'GET':
                review_dict = review.to_dict()

                response = make_response(
                    review_dict,
                    200
                )

                return response

            elif request.method == 'PATCH':
                for attr in request.form:
                    setattr(review, attr, request.form.get(attr))

                db.session.add(review)
                db.session.commit()

                review_dict = review.to_dict()

                response = make_response(
                    review_dict,
                    200
                )

                return response

            elif request.method == 'DELETE':
                db.session.delete(review)
                db.session.commit()

                response_body = {
                    "delete_successful": True,
                    "message": "Review deleted."
                }

                response = make_response(
                    response_body,
                    200
                )

                return response



    @app.route('/users')
    def users():

        users = []
        for user in User.query.all():
            user_dict = user.to_dict()
            users.append(user_dict)

        response = make_response(
            users,
            200
        )

        return response




    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
