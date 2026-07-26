
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Recipe, RecipeIngredient, Tag
from app.schemas.schemas import RecipeCreate, RecipeOut, RecipeUpdate

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.get("", response_model=list[RecipeOut])
def get_recipes(
    tag_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Recipe)
    if tag_id:
        query = query.filter(Recipe.tags.any(Tag.id == tag_id))
    if search:
        query = query.filter(Recipe.title.ilike(f"%{search}%"))
    return query.order_by(Recipe.title.asc()).all()


@router.post("", response_model=RecipeOut, status_code=status.HTTP_201_CREATED)
def create_recipe(recipe_in: RecipeCreate, db: Session = Depends(get_db)):
    recipe_data = recipe_in.model_dump(exclude={"tag_ids", "ingredients"})
    recipe = Recipe(**recipe_data)

    if recipe_in.tag_ids:
        tags = db.query(Tag).filter(Tag.id.in_(recipe_in.tag_ids)).all()
        recipe.tags = tags

    db.add(recipe)
    db.flush()

    for ing in recipe_in.ingredients:
        ri = RecipeIngredient(
            recipe_id=recipe.id,
            ingredient_id=ing.ingredient_id,
            display_amount=ing.display_amount,
        )
        db.add(ri)

    db.commit()
    db.refresh(recipe)
    return recipe


@router.get("/{recipe_id}", response_model=RecipeOut)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.put("/{recipe_id}", response_model=RecipeOut)
def update_recipe(recipe_id: int, recipe_in: RecipeUpdate, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    data = recipe_in.model_dump(exclude_unset=True, exclude={"tag_ids", "ingredients"})
    for key, value in data.items():
        setattr(recipe, key, value)

    if recipe_in.tag_ids is not None:
        tags = db.query(Tag).filter(Tag.id.in_(recipe_in.tag_ids)).all()
        recipe.tags = tags

    if recipe_in.ingredients is not None:
        db.query(RecipeIngredient).filter(RecipeIngredient.recipe_id == recipe_id).delete()
        for ing in recipe_in.ingredients:
            ri = RecipeIngredient(
                recipe_id=recipe.id,
                ingredient_id=ing.ingredient_id,
                display_amount=ing.display_amount,
            )
            db.add(ri)

    db.commit()
    db.refresh(recipe)
    return recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    db.delete(recipe)
    db.commit()
    return None
