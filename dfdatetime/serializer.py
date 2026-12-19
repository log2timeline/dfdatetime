"""The date and time values serializer."""

from dfdatetime import factory


class Serializer:
    """Date and time values serializer."""

    @classmethod
    def ConvertDateTimeValuesToJSON(cls, date_time_values):
        """Converts a date and time values object into a JSON dictionary.

        The resulting dictionary of the JSON serialized objects consists of:
        {
            '__type__': 'DateTimeValues'
            '__class_name__': 'RFC2579DateTime'
            ...
        }

        Here '__type__' indicates the object base type. In this case
        'DateTimeValues'. The rest of the elements of the dictionary make up the
        date and time value object properties.

        Args:
          date_time_values (dfdatetime.DateTimeValues): date and time values.

        Returns:
          dict[str, object]: JSON serialized objects.
        """
        return date_time_values.CopyToSerializableDict()

    @classmethod
    def ConvertJSONToDateTimeValues(cls, json_dict):
        """Converts a JSON dict into a date time values object.

        The dictionary of the JSON serialized objects consists of:
        {
            '__type__': 'DateTimeValues'
            '__class_name__': 'RFC2579DateTime'
            ...
        }

        Here '__type__' indicates the object base type. In this case this should
        be 'DateTimeValues'. The rest of the elements of the dictionary make up the
        date time values object properties.

        Args:
          json_dict (dict[str, object]): JSON serialized objects.

        Returns:
          dfdatetime.DateTimeValues: date and time values.

        Raises:
          KeyError: if date and time values type is not supported by factory.
          ValueError: if the serialized object type is not DateTimeValues.
        """
        json_dict = dict(json_dict)

        if json_dict.pop("__type__", None) != "DateTimeValues":
            raise ValueError("Unsupported serialized object type.")

        class_name = json_dict.pop("__class_name__", None)

        if class_name not in (
            "TimeElements",
            "TimeElementsWithFractionOfSecond",
            "TimeElementsInMilliseconds",
            "TimeElementsInMicroseconds",
            "TimeElementsInNanoseconds",
        ):
            json_dict.pop("is_delta", None)

        is_local_time = json_dict.pop("is_local_time", None)
        time_zone_hint = json_dict.pop("time_zone_hint", None)

        if class_name in ("InvalidTime", "Never", "NotSet"):
            json_dict.pop("string", None)

        has_time_zone_offset = False
        time_zone_offset = None
        if class_name in (
            "GolangTime",
            "InvalidTime",
            "Never",
            "NotSet",
            "RFC2579DateTime",
            "SemanticTime",
        ):
            has_time_zone_offset = "time_zone_offset" in json_dict
            time_zone_offset = json_dict.pop("time_zone_offset", None)

        if class_name in ("InvalidTime", "Never", "NotSet", "SemanticTime"):
            json_dict.pop("precision", None)

        date_time = factory.Factory.NewDateTimeValues(class_name, **json_dict)
        if (
            class_name
            in (
                "GolangTime",
                "InvalidTime",
                "Never",
                "NotSet",
                "RFC2579DateTime",
                "SemanticTime",
            )
            and has_time_zone_offset
        ):
            date_time.time_zone_offset = time_zone_offset
        if is_local_time:
            date_time.is_local_time = is_local_time
        if time_zone_hint:
            date_time.time_zone_hint = time_zone_hint

        return date_time
