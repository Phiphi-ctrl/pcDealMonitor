from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from pcdeal.models import Build, Component


class BuildRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, build: Build) -> Build:
        self.session.add(build)
        self.session.flush()
        return build

    def get_by_slug(self, slug: str) -> Build | None:
        statement = select(Build).where(Build.slug == slug).options(selectinload(Build.components))
        return self.session.scalars(statement).first()

    def get_by_id(self, build_id: int) -> Build | None:
        statement = select(Build).where(Build.id == build_id).options(selectinload(Build.components))
        return self.session.scalars(statement).first()

    def list(self) -> list[Build]:
        statement = select(Build).order_by(Build.name)
        return list(self.session.scalars(statement))

    def delete(self, build: Build) -> None:
        self.session.execute(delete(Component).where(Component.build_id == build.id))
        self.session.delete(build)
        self.session.flush()
