from app.models.company import Company
from app.models.product import Product
from app.models.service import Service
from app.models.leadership import Leadership
from app.models.location import Location
from app.models.contact import Contact
from app.models.faq import FAQ


SEARCH_REGISTRY = {

    "company": {

        "model": Company,

        "fields": [

            "name",

            "about",

            "mission",

            "vision"

        ]

    },

    "product": {

        "model": Product,

        "fields": [

            "product_name",

            "description",

            "business_problem"

        ]

    },

    "service": {

        "model": Service,

        "fields": [

            "service_name",

            "detailed_description",

            "business_value"

        ]

    },

    "leadership": {

        "model": Leadership,

        "fields": [

            "full_name",

            "designation",

            "biography"

        ]

    },

    "location": {

        "model": Location,

        "fields": [

            "country",

            "city"

        ]

    },

    "contact": {

        "model": Contact,

        "fields": [

            "email",

            "website"

        ]

    },

    "faq": {

        "model": FAQ,

        "fields": [

            "question",

            "answer"

        ]

    }

}