from django.db import migrations

CREATE_TRIGGER = """
CREATE OR REPLACE FUNCTION catalog_product_search_vector_update() RETURNS trigger AS $$
BEGIN
  NEW.search_vector :=
    setweight(to_tsvector('english', coalesce(NEW.name, '')), 'A') ||
    setweight(to_tsvector('english', coalesce(NEW.description, '')), 'B');
  RETURN NEW;
END
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS catalog_product_search_vector_trigger ON catalog_product;
CREATE TRIGGER catalog_product_search_vector_trigger
BEFORE INSERT OR UPDATE OF name, description ON catalog_product
FOR EACH ROW EXECUTE FUNCTION catalog_product_search_vector_update();

UPDATE catalog_product
SET search_vector =
  setweight(to_tsvector('english', coalesce(name, '')), 'A') ||
  setweight(to_tsvector('english', coalesce(description, '')), 'B');
"""

DROP_TRIGGER = """
DROP TRIGGER IF EXISTS catalog_product_search_vector_trigger ON catalog_product;
DROP FUNCTION IF EXISTS catalog_product_search_vector_update();
"""


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(CREATE_TRIGGER, DROP_TRIGGER),
    ]
