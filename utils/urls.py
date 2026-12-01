from flask import request, url_for


def url_with(**changes):
    return url_for(request.endpoint, **{**request.args.to_dict(), **changes})
