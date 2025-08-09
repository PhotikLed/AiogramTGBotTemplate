import src.data
import src.data.models.users


# class SQLOperations:
#     def __init__(self):
#         self.db_sess = src.data.db_session.create_session()
#
#     def add_user_if_not_in_base(self, user_id, first_name):
#         if self.db_sess.query(src.data.models.users.User).filter_by(id=user_id).first() is None:
#             user = src.data.models.users.User(id=user_id, username=first_name)
#             self.db_sess.add(user)
#             self.db_sess.commit()


# Асинхронная версия
class AsyncSQLOperations:
    async def add_user_if_not_in_base(self, user_id, first_name):
        async with src.data.db_session.create_async_session() as session:
            result = await session.execute(
                src.data.models.users.User.__table__.select().where(
                    src.data.models.users.User.id == user_id
                )
            )
            user = result.first()
            if user is None:
                new_user = src.data.models.users.User(id=user_id, username=first_name)
                session.add(new_user)
                await session.commit()
