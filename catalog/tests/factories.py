from catalog.models import Category, Product, Tag


def make_catalog():
    tents = Category.objects.create(name="Tents and shelters", slug="tents")
    sleep = Category.objects.create(name="Sleep systems", slug="sleep")
    waterproof = Tag.objects.create(name="Waterproof", slug="waterproof")
    ultralight = Tag.objects.create(name="Ultralight", slug="ultralight")
    family = Tag.objects.create(name="Family", slug="family")

    ridgeline = Product.objects.create(
        name="Ridgeline 2",
        slug="ridgeline-2",
        description="A backpacking tent with a full-coverage rainfly and taped seams.",
        category=tents,
    )
    ridgeline.tags.set([waterproof, ultralight])

    meadow = Product.objects.create(
        name="Meadow Dome 4",
        slug="meadow-dome-4",
        description="A cabin-style family tent with standing height and two rooms.",
        category=tents,
    )
    meadow.tags.set([family])

    pad = Product.objects.create(
        name="Nimbus Insulated Pad",
        slug="nimbus-insulated-pad",
        description="An inflatable sleeping pad with reflective insulation.",
        category=sleep,
    )
    pad.tags.set([ultralight])

    rain_cover = Product.objects.create(
        name="Rain Cover 50",
        slug="rain-cover-50",
        description="A pack rain cover for a wet ridge walk.",
        category=tents,
    )
    rain_cover.tags.set([waterproof])

    return {
        "tents": tents,
        "sleep": sleep,
        "waterproof": waterproof,
        "ultralight": ultralight,
        "family": family,
        "ridgeline": ridgeline,
        "meadow": meadow,
        "pad": pad,
        "rain_cover": rain_cover,
    }
