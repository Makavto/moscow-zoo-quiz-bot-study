import json

from aiogram.types import User as TelegramUser
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import Config
from app.models import Base, Feedback, QuizResult, User


class Database:
    def __init__(self, config: Config) -> None:
        self.engine = create_async_engine(
            config.database_url,
            echo=False,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
        )
        self.session_factory = async_sessionmaker(
            self.engine,
            expire_on_commit=False,
            class_=AsyncSession,
        )

    async def init(self) -> None:
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def close(self) -> None:
        await self.engine.dispose()

    async def upsert_user(self, telegram_user: TelegramUser) -> None:
        async with self.session_factory() as session:
            user = await session.get(User, telegram_user.id)

            if user is None:
                user = User(
                    telegram_id=telegram_user.id,
                    username=telegram_user.username,
                    first_name=telegram_user.first_name,
                )
                session.add(user)
            else:
                user.username = telegram_user.username
                user.first_name = telegram_user.first_name

            await session.commit()

    async def save_quiz_result(
        self,
        user_id: int,
        animal_key: str,
        score: int,
        answers: list[dict],
    ) -> QuizResult:
        async with self.session_factory() as session:
            result = QuizResult(
                user_id=user_id,
                animal_key=animal_key,
                score=score,
                answers_json=json.dumps(
                    answers,
                    ensure_ascii=False,
                ),
            )
            session.add(result)
            await session.commit()
            await session.refresh(result)
            return result

    async def get_latest_result(
        self,
        user_id: int,
    ) -> QuizResult | None:
        async with self.session_factory() as session:
            statement = (
                select(QuizResult)
                .where(QuizResult.user_id == user_id)
                .order_by(QuizResult.created_at.desc())
                .limit(1)
            )
            result = await session.execute(statement)
            return result.scalar_one_or_none()

    async def save_feedback(
        self,
        user_id: int,
        text: str,
        rating: int | None,
    ) -> Feedback:
        async with self.session_factory() as session:
            feedback = Feedback(
                user_id=user_id,
                text=text,
                rating=rating,
            )
            session.add(feedback)
            await session.commit()
            await session.refresh(feedback)
            return feedback

    async def get_statistics(self) -> dict[str, int]:
        async with self.session_factory() as session:
            users_count = await session.scalar(
                select(func.count()).select_from(User)
            )
            results_count = await session.scalar(
                select(func.count()).select_from(QuizResult)
            )
            feedback_count = await session.scalar(
                select(func.count()).select_from(Feedback)
            )

            return {
                "users": int(users_count or 0),
                "results": int(results_count or 0),
                "feedback": int(feedback_count or 0),
            }
