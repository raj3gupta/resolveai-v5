# Artwork upload validation

Search phrases: LIMIT_FILE_SIZE, upload size limit, file too large, LIMIT_UNEXPECTED_FILE, unexpected field, unsupported media type, missing content or style.

Check the request’s field names, file sizes, and media types against the artwork API’s upload rules. Ask the caller to correct the request, then retry with two valid images. Record the actual validator error so a generic HTTP 500 can be traced to the rejected field.
