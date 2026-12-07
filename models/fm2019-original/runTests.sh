#!/bin/bash
ant clean && ant deploy &&
(cd dist/ && java -Xmx8g -jar abstract-execution-tests.jar)
