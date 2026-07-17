from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from pcdeal.models import Component


class ComponentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, component: Component) -> Component:
        self.session.add(component)
        self.session.flush()
        return component

    def get_by_slug(self, slug: str) -> Component | None:
        statement = select(Component).where(Component.slug == slug).options(joinedload(Component.build))
        return self.session.scalars(statement).first()

    def get_by_id(self, component_id: int) -> Component | None:
        statement = select(Component).where(Component.id == component_id).options(joinedload(Component.build))
        return self.session.scalars(statement).first()

    def list_for_build(self, build_id: int) -> list[Component]:
        statement = select(Component).where(Component.build_id == build_id).order_by(Component.id)
        return list(self.session.scalars(statement))

    def delete(self, component: Component) -> None:
        self.session.delete(component)
        self.session.flush()
